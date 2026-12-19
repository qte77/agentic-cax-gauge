"""Scheduled check: has the brand kit's `eyerest.css` moved past the committed copy?

The workflow (`.github/workflows/brand-kit-check.yml`) fetches the kit's current file and the
commit that last changed it; this script only compares. Exit codes, which the workflow maps and
fails on anything else:

- 0: nothing new (same version, same bytes). No report is written.
- 1: newer version, or changed bytes at the same version. A non-empty report is written.
- 2: the kit file or the record could not be read, or the kit's version went down.

Nothing is copied or edited here: taking a newer kit is a reviewed change by hand.
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

_VERSION = re.compile(r"kit version:\s*(\d+)\.(\d+)\.(\d+)")
SOURCE = "https://github.com/qte77/qte77/blob/main/brand/ui-kit/eyerest.css"


def parse_version(css: str) -> tuple[int, int, int]:
    """Read the `kit version: X.Y.Z` header line; raise ValueError if there is none."""
    found = _VERSION.search(css)
    if not found:
        raise ValueError("no 'kit version:' line in the kit file")
    major, minor, patch = (int(g) for g in found.groups())
    return major, minor, patch


def _recorded_version(text: str) -> tuple[int, int, int]:
    """The recorded `kit_version`: exactly three numeric parts, else ValueError."""
    found = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", text)
    if not found:
        raise ValueError(f"recorded kit_version {text!r} is not X.Y.Z")
    major, minor, patch = (int(g) for g in found.groups())
    return major, minor, patch


def compare(recorded: dict[str, str], kit: bytes, commit: str) -> str:
    """Return a Markdown report when the kit is newer or changed, else an empty string.

    `kit` is the file's raw bytes, so the digest equals `sha256sum` of the file.
    """
    old = _recorded_version(recorded["kit_version"])
    new = parse_version(kit.decode("utf-8"))
    if new < old:
        raise ValueError(f"kit version {new} is older than the recorded {old}")
    new_text = ".".join(str(p) for p in new)
    digest = hashlib.sha256(kit).hexdigest()
    if new == old and digest == recorded["sha256"]:
        return ""
    what = (
        f"The kit is at version {new_text}; the committed copy is {recorded['kit_version']}."
        if new > old
        else f"The kit file changed at the same version ({new_text}): the bytes differ."
    )
    return (
        "# Brand kit has a newer `eyerest.css`\n\n"
        f"{what}\n\n"
        f"- Source: {SOURCE}\n"
        f"- Kit commit that last changed it: `{commit}` (committed copy: "
        f"`{recorded['kit_commit']}`)\n"
        f"- SHA-256 now: `{digest}` (committed copy: `{recorded['sha256']}`)\n\n"
        "To take it: copy the file unedited to `src/caxgauge/brand/eyerest.css` "
        "(`site/eyerest.css` links to it), update `src/caxgauge/brand/kit.json`, then "
        "regenerate the reports with `make site` and look at a dark-scheme screenshot. "
        "This issue is edited in place while open.\n"
    )


def main(argv: list[str]) -> int:
    """Compare and write the report; return the exit code documented above."""
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--recorded", type=Path, required=True, help="kit.json beside the copy")
    ap.add_argument("--kit-css", type=Path, required=True, help="the kit's current eyerest.css")
    ap.add_argument("--kit-commit", required=True, help="commit that last changed the kit file")
    ap.add_argument("--report", type=Path, required=True, help="where to write the report")
    args = ap.parse_args(argv)
    try:
        recorded = json.loads(args.recorded.read_text(encoding="utf-8"))
        kit = args.kit_css.read_bytes()
        out = compare(recorded, kit, args.kit_commit)
    except (OSError, ValueError, KeyError) as err:  # UnicodeDecodeError is a ValueError
        print(f"brand_kit_check: {err}", file=sys.stderr)
        return 2
    if not out:
        print("brand_kit_check: nothing new")
        return 0
    args.report.write_text(out)
    print(out)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
