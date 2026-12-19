"""Weekly watch on the CAD and BIM tools this repo uses (plan 001 §5, row WATCH).

For each upstream repo it reads the newest release tag, the licence field, the licence
file's path and git SHA, the archived flag and the canonical repo name, and compares them
with the last run. The last run's values live in a hidden block of the report issue's body,
so no state file is committed. Nothing is updated automatically and no model is involved.

Exit codes: 0 = nothing new, 1 = news (or a first run) with a non-empty report, 2 = failure
(every source unreachable, unreadable state, no token, a crash). The workflow fails on 2.

Everything the API returns is untrusted: a value is accepted only if it matches a strict
character pattern, otherwise that source is skipped and keeps its old state.
"""

import argparse
import http.client
import json
import os
import re
import sys
import urllib.error
import urllib.request
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any, cast

API = "https://api.github.com"
STATE_PREFIX = "<!-- upstream-watch-state: "
STATE_RE = re.compile(r"<!-- upstream-watch-state: (\{[^\n]*\}) -->")
MAX_PAGES = 10  # of 100 releases; IfcOpenShell's tool tags bury the one wanted
TIMEOUT_S = 20

Snapshot = dict[str, Any]
Get = Callable[[str], object]

_NAME = re.compile(r"[A-Za-z0-9_.-]{1,100}/[A-Za-z0-9_.-]{1,100}")
_TAG = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+-]{0,79}")
_SPDX = re.compile(r"[A-Za-z0-9][A-Za-z0-9.+-]{0,63}")
_PATH = re.compile(r"[A-Za-z0-9._-]{1,64}")
_SHA = re.compile(r"[0-9a-f]{40}|none")


@dataclass(frozen=True)
class Repo:
    """One watched repo; `prefix` picks its release tag out of a mixed release list."""

    name: str  # canonical `owner/repo` (read through the API 2026-12-18)
    prefix: str | None = None


REPOS = (
    Repo("build123d/build123d"),
    Repo("CadQuery/OCP"),
    Repo("CadQuery/cadquery"),
    Repo("mikedh/trimesh"),
    # Reason: the repo releases several tools and nightly Bonsai builds; "latest" is the wrong one.
    Repo("IfcOpenShell/IfcOpenShell", prefix="ifcopenshell-python-"),
)


class SourceError(Exception):
    """One source could not be read safely. The message is report-safe: no API text in it."""

    def __init__(self, message: str, code: int | None = None) -> None:
        """Keep the report-safe message and the HTTP status, if any."""
        super().__init__(message)
        self.code = code  # the HTTP status, when the failure was one


class StateError(Exception):
    """The stored state is present in the issue body but unreadable."""


def _match(pattern: re.Pattern[str], value: object, what: str) -> str:
    if not isinstance(value, str) or pattern.fullmatch(value) is None:
        raise SourceError(f"unexpected characters in {what}")
    return value


def _obj(value: object, what: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise SourceError(f"unexpected shape of {what}")
    return value  # pyright: ignore[reportUnknownVariableType]


def _read(get: Get, path: str, what: str) -> object:
    try:
        return get(path)
    except urllib.error.HTTPError as exc:
        raise SourceError(f"HTTP {exc.code} reading {what}", exc.code) from None
    except (OSError, ValueError, http.client.HTTPException):
        raise SourceError(f"unreachable reading {what}") from None


def _newest_tag(name: str, prefix: str | None, get: Get) -> str:
    if prefix is None:
        latest = _obj(
            _read(get, f"/repos/{name}/releases/latest", "latest release"), "latest release"
        )
        return _match(_TAG, latest.get("tag_name"), "tag")
    for page in range(1, MAX_PAGES + 1):
        releases = _read(get, f"/repos/{name}/releases?per_page=100&page={page}", "releases")
        if not isinstance(releases, list):
            raise SourceError("unexpected response reading releases")
        if not releases:
            break
        for item in cast("list[object]", releases):
            rel = _obj(item, "release")
            tag = rel.get("tag_name")
            final = rel.get("draft") is not True and rel.get("prerelease") is not True
            if final and isinstance(tag, str) and tag.startswith(prefix):
                return _match(_TAG, tag, "tag")
    raise SourceError(f"no release with the prefix {prefix}")


GONE: Snapshot = {
    "name": "",
    "tag": "gone",
    "license": "none",
    "license_path": "none",
    "license_sha": "none",
    "archived": False,
}


def fetch_snapshot(name: str, prefix: str | None, get: Get) -> Snapshot:
    """Read one repo's five values; raise SourceError if any is missing or unsafe."""
    try:
        repo = _obj(_read(get, f"/repos/{name}", "repo"), "repo")
    except SourceError as exc:
        if exc.code == 404:
            return dict(GONE, name=name)  # deleted or private: news, not a skip
        raise
    archived = repo.get("archived")
    if not isinstance(archived, bool):
        raise SourceError("unexpected shape of the archived flag")
    lic = repo.get("license")
    spdx = "none" if lic is None else _obj(lic, "licence field").get("spdx_id")
    try:
        licfile = _obj(_read(get, f"/repos/{name}/license", "licence file"), "licence file")
    except SourceError as exc:
        if exc.code != 404:
            raise
        licfile = {"path": "none", "sha": "none"}  # no licence file: a removed licence is news
    return {
        "name": _match(_NAME, repo.get("full_name"), "repo name"),
        "tag": _newest_tag(name, prefix, get),
        "license": _match(_SPDX, spdx, "licence field"),
        "license_path": _match(_PATH, licfile.get("path"), "licence path"),
        "license_sha": _match(_SHA, licfile.get("sha"), "licence sha"),
        "archived": archived,
    }


def encode_state(today: date, repos: dict[str, Snapshot]) -> str:
    """The state as a hidden HTML comment, sorted so equal state encodes equally."""
    payload = json.dumps(
        {"date": today.isoformat(), "repos": repos}, separators=(",", ":"), sort_keys=True
    )
    return f"{STATE_PREFIX}{payload} -->"


def _check_snapshot(key: object, snap: object) -> Snapshot:
    try:
        _match(_NAME, key, "state key")
        snap = _obj(snap, "state entry")
        if set(snap) != {"name", "tag", "license", "license_path", "license_sha", "archived"}:
            raise SourceError("keys")
        out: Snapshot = {
            "name": _match(_NAME, snap["name"], "name"),
            "tag": _match(_TAG, snap["tag"], "tag"),
            "license": _match(_SPDX, snap["license"], "licence"),
            "license_path": _match(_PATH, snap["license_path"], "path"),
            "license_sha": _match(_SHA, snap["license_sha"], "sha"),
            "archived": snap["archived"],
        }
        if not isinstance(out["archived"], bool):
            raise SourceError("archived")
    except SourceError as exc:
        raise StateError(f"bad state entry: {exc}") from None
    return out


def decode_state(body: str) -> dict[str, Snapshot] | None:
    """Read the state from an issue body: None for an empty body (first run).

    Raises:
        StateError: the body has text but no valid state block.
    """
    if not body.strip():
        return None
    match = STATE_RE.search(body)
    if match is None:
        raise StateError("no state block in the previous issue body")
    try:
        data = json.loads(match.group(1))
        date.fromisoformat(data["date"])
        raw = data["repos"]
    except (ValueError, KeyError, TypeError, RecursionError):
        raise StateError("state block is not valid") from None
    if not isinstance(raw, dict):
        raise StateError("state block is not valid")
    return {str(k): _check_snapshot(k, v) for k, v in cast("dict[object, object]", raw).items()}


def compare(old: Snapshot, new: Snapshot) -> list[str]:
    """Human-readable changes from `old` to `new`; empty when nothing changed."""
    out: list[str] = []
    if new["tag"] == "gone" and old["tag"] != "gone":
        return ["repo gone: no longer readable (HTTP 404), deleted or private"]
    if old["name"] != new["name"]:
        out.append(f"renamed: `{old['name']}` is now `{new['name']}`")
    if old["tag"] != new["tag"]:
        out.append(f"new release tag: `{old['tag']}` -> `{new['tag']}`")
    if old["license"] != new["license"]:
        out.append(f"licence field: `{old['license']}` -> `{new['license']}`")
    if old["license_path"] != new["license_path"]:
        out.append(f"licence file path: `{old['license_path']}` -> `{new['license_path']}`")
    if old["license_sha"] != new["license_sha"]:
        out.append(
            f"licence text changed (`{new['license_path']}` sha "
            f"`{old['license_sha'][:7]}` -> `{new['license_sha'][:7]}`)"
        )
    if old["archived"] != new["archived"]:
        out.append(f"archived: {old['archived']} -> {new['archived']}")
    return out


def _render(
    today: date,
    news: list[str],
    skipped: list[tuple[str, str]],
    state: dict[str, Snapshot],
    first_run: bool,
) -> str:
    lines = [f"# Upstream watch, {today.isoformat()}", ""]
    if first_run:
        lines += ["First run: no earlier state, so the values below are the baseline.", ""]
    lines += ["## News" if news else "## Nothing new", ""]
    lines += [f"- {n}" for n in news]
    if skipped:
        lines += ["", "## Skipped (old state kept)", ""]
        lines += [f"- `{name}`: {why}" for name, why in skipped]
    lines += [
        "",
        "## Current values",
        "",
        "| Repo | Release tag | Licence | Licence file | Archived |",
    ]
    lines += ["|---|---|---|---|---|"]
    for name in sorted(state):
        s = state[name]
        lines.append(
            f"| `{s['name']}` | `{s['tag']}` | `{s['license']}` | "
            f"`{s['license_path']}` `{s['license_sha'][:7]}` | {s['archived']} |"
        )
    lines += ["", GREEN_LINE]
    return "\n".join(lines) + "\n\n" + encode_state(today, state) + "\n"


def run(get: Get, prev_body: str, today: date) -> tuple[int, str, list[str]]:
    """Fetch every source and compare. Returns (exit code, report, warnings)."""
    try:
        prev = decode_state(prev_body)
    except StateError as exc:
        return 2, "", [f"unreadable state: {exc}"]
    fetched: dict[str, Snapshot] = {}
    skipped: list[tuple[str, str]] = []
    for repo in REPOS:
        try:
            fetched[repo.name] = fetch_snapshot(repo.name, repo.prefix, get)
        except SourceError as exc:
            skipped.append((repo.name, str(exc)))
    warnings = [f"{name} skipped: {why}" for name, why in skipped]
    if not fetched:
        return 2, "", ["every source was unreachable or unsafe", *warnings]
    news: list[str] = []
    for name, snap in fetched.items():
        old = (prev or {}).get(name)
        if old is None:
            if prev is not None:
                news.append(f"`{name}`: no earlier state, now at `{snap['tag']}`")
            continue
        news += [f"`{name}`: {c}" for c in compare(old, snap)]
    state = {**{k: v for k, v in (prev or {}).items() if k in {r.name for r in REPOS}}, **fetched}
    if prev is None:
        news = [f"`{name}`: baseline `{s['tag']}`" for name, s in sorted(fetched.items())]
    report = _render(today, news, skipped, state, first_run=prev is None)
    return (1 if news else 0), report, warnings


class _SameHostRedirect(urllib.request.HTTPRedirectHandler):
    """Follow a redirect only within https://api.github.com, so the token never leaves it."""

    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: Any,  # noqa: ANN401
        code: int,
        msg: str,
        headers: Any,  # noqa: ANN401
        newurl: str,
    ) -> urllib.request.Request | None:
        if not newurl.startswith(f"{API}/"):
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


GREEN_LINE = "Green means the watch ran, not that the upstream is safe to adopt."


def _section(lines: list[str], heading: str) -> list[str]:
    if heading not in lines:
        return []
    out: list[str] = []
    for ln in lines[lines.index(heading) + 1 :]:
        if ln.startswith("## "):
            break
        out.append(ln)
    return out


def news_comment(report: str) -> str:
    """The comment for a run with news: date line, News, a skip count, the green caveat.

    The state block and the values table stay in the issue body.
    """
    lines = report.splitlines()
    out = [*lines[:1], *_section(lines, "## News")]
    skipped = [ln for ln in _section(lines, "## Skipped (old state kept)") if ln.startswith("- ")]
    if skipped:
        out += [
            "",
            f"{len(skipped)} source(s) skipped this run (old state kept); see the issue body.",
        ]
    out += ["", GREEN_LINE]
    return "\n".join(out).strip() + "\n"


def _http_get(token: str) -> Get:
    opener = urllib.request.build_opener(_SameHostRedirect)

    def get(path: str) -> object:
        req = urllib.request.Request(  # noqa: S310 - API is a fixed https URL
            f"{API}{path}",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "upstream-watch",
            },
        )
        with opener.open(req, timeout=TIMEOUT_S) as resp:
            return json.load(resp)

    return get


def main(argv: Sequence[str] | None = None) -> int:
    """Command line: read the previous issue body, write the report, return the exit code."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument(
        "--prev-body", type=Path, required=True, help="previous issue body (may be empty)"
    )
    parser.add_argument("--report", type=Path, required=True, help="where to write the report")
    parser.add_argument(
        "--comment", type=Path, help="where to write the comment for a run with news"
    )
    args = parser.parse_args(argv)
    token = os.environ.get("GH_TOKEN", "")
    if not token:
        print("::error::GH_TOKEN is not set")
        return 2
    prev = args.prev_body.read_text(encoding="utf-8") if args.prev_body.exists() else ""
    code, report, warnings = run(_http_get(token), prev, datetime.now(UTC).date())
    for w in warnings:
        print(f"::warning::{w}" if code != 2 else f"::error::{w}")
    if report:
        args.report.write_text(report, encoding="utf-8")
    if args.comment is not None:
        args.comment.unlink(missing_ok=True)  # never leave last run's comment behind
        if code == 1:
            args.comment.write_text(news_comment(report), encoding="utf-8")
    print(f"exit={code} skipped={len([w for w in warnings if 'skipped' in w])}")
    return code


def _entry() -> int:
    """Any unexpected error exits 2, never 1 (which means news)."""
    try:
        return main()
    except SystemExit:
        raise
    except Exception as exc:
        print(f"::error::upstream_watch crashed: {type(exc).__name__}")
        return 2


if __name__ == "__main__":
    sys.exit(_entry())
