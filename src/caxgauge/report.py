"""One human review artifact per part: render beside per-check verdicts (plan §7.1 wave 3).

The verdict is only ever `fail` (some check failed), `review` (nothing obviously broken —
a human looks at the render and decides) or `preflight-only` (nothing failed, but there is no
render, so there is nothing for a human to decide on). There is no `pass` and never "verified"
(`.claude/rules/verification-honesty.md`). Writes `report.json` for machines and
`report.html` for the human.
"""

import hashlib
import html
import json
import os
import shutil
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

from caxgauge.intent import Intent
from caxgauge.verify.substrate import VIEWER_DIR
from caxgauge.verify.types import (
    NECESSARY_NOT_SUFFICIENT,
    BrowserResult,
    CheckResult,
    PreflightResult,
    RenderedView,
    RenderResult,
    Status,
)

Verdict = Literal["fail", "review", "preflight-only"]


class Report(BaseModel):
    """Everything a human needs to decide on one part."""

    model_config = ConfigDict(frozen=True)

    mesh: Path
    mesh_sha256: str | None = None
    verdict: Verdict
    checks: tuple[CheckResult, ...]
    views: tuple[RenderedView, ...]
    render_skipped: bool
    source: Path | None = None
    intent: Intent | None = None

    @property
    def skipped(self) -> tuple[CheckResult, ...]:
        """Checks that checked nothing (no bound, or no tooling)."""
        return tuple(c for c in self.checks if c.status is Status.SKIP)


def build_report(
    mesh: Path,
    preflight: PreflightResult,
    browser: BrowserResult,
    render: RenderResult,
    *,
    source: Path | None = None,
    intent: Intent | None = None,
) -> Report:
    """Combine all results into a verdict.

    Any `FAIL` makes it `fail`; otherwise a skipped render makes it `preflight-only` (the
    primary gate did not run); otherwise `review`.

    `source` is the part's design script, shown beside the renders so the human can compare
    intent with result. It informs the review only: it is never a check and never gates.
    The same holds for `intent`, the features the design claims the part has.
    """
    # Hashed after preflight and render read the same path: a file identity only, it says nothing
    # about whether the part is right.
    mesh_sha256 = hashlib.sha256(mesh.read_bytes()).hexdigest() if mesh.is_file() else None
    checks = (
        *preflight.checks,
        CheckResult(name="browser_load", status=browser.status, detail=browser.detail),
        CheckResult(name="render", status=render.status, detail=render.detail),
    )
    render_skipped = render.status is Status.SKIP
    verdict: Verdict = "review"
    if any(c.status is Status.FAIL for c in checks):
        verdict = "fail"
    elif render_skipped:
        verdict = "preflight-only"
    return Report(
        mesh=mesh,
        mesh_sha256=mesh_sha256,
        verdict=verdict,
        checks=checks,
        views=render.views,
        render_skipped=render_skipped,
        source=source,
        intent=intent,
    )


def write_report(report: Report, out_dir: Path, *, orbit: bool = False) -> tuple[Path, Path]:
    """Write `report.json` and `report.html` into `out_dir`; return both paths.

    With `orbit`, also copy the packaged viewer (2.1 MB) to `out_dir/viewer/` and the mesh to
    `out_dir/mesh.stl`, and embed the interactive orbit in the HTML. The JSON never changes.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "report.json"
    html_path = out_dir / "report.html"
    json_path.write_text(json.dumps(_as_json(report, out_dir), indent=2) + "\n")
    if orbit:
        _copy_orbit_assets(report.mesh, out_dir)
    html_path.write_text(_as_html(report, out_dir, orbit=orbit))
    return json_path, html_path


def _copy_orbit_assets(mesh: Path, out_dir: Path) -> None:
    shutil.copytree(VIEWER_DIR, out_dir / "viewer", dirs_exist_ok=True)
    target = out_dir / "mesh.stl"
    if not (target.exists() and target.samefile(mesh)):
        shutil.copyfile(mesh, target)


def _rel(path: Path, out_dir: Path) -> str:
    return Path(os.path.relpath(path, out_dir)).as_posix()


def _as_json(report: Report, out_dir: Path) -> dict[str, object]:
    data: dict[str, object] = {
        "mesh": report.mesh.as_posix(),
        "mesh_sha256": report.mesh_sha256,
        "verdict": report.verdict,
        "label": NECESSARY_NOT_SUFFICIENT,
        "checks": [
            {"name": c.name, "status": c.status.value, "detail": c.detail} for c in report.checks
        ],
        "skipped": [c.name for c in report.skipped],
        "views": [{"name": v.name, "path": _rel(v.path, out_dir)} for v in report.views],
        "source": report.source.as_posix() if report.source else None,
    }
    # Only when given, and only the fields the file states.
    if report.intent is not None:
        data["intent"] = report.intent.model_dump(mode="json", exclude_unset=True)
    return data


def _hash_html(sha256: str | None) -> str:
    value = f"<code>{sha256}</code>" if sha256 else "not available"
    return (
        f'<p class="hash">Mesh SHA-256: {value} (identifies the file, not a correctness claim)</p>'
    )


_BRAND_CSS = Path(__file__).parent / "brand" / "eyerest.css"

# Status chips are this repo's colours, not the kit's (verification-honesty: the colour that
# says "fail" or "review" is not a brand decision). Each chip names its own text colour.
_STYLE = """
:root {
  --status-fail-bg: #fde2e1; --status-fail-fg: #5c1a17;
  --status-review-bg: #fff4d6; --status-review-fg: #4a3500;
  --status-preflight-only-bg: #e8e8ed; --status-preflight-only-fg: #2a2a30;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --status-fail-bg: #4a1f1c; --status-fail-fg: #fbd5d2;
    --status-review-bg: #4a3a10; --status-review-fg: #fbe9b0;
    --status-preflight-only-bg: #34343c; --status-preflight-only-fg: #e4e4ea;
  }
}
:root[data-theme="dark"] {
  --status-fail-bg: #4a1f1c; --status-fail-fg: #fbd5d2;
  --status-review-bg: #4a3a10; --status-review-fg: #fbe9b0;
  --status-preflight-only-bg: #34343c; --status-preflight-only-fg: #e4e4ea;
}
body { font: 14px/1.5 system-ui, sans-serif; margin: 16px; color: var(--text);
       background: var(--bg); }
a { color: var(--link); }
h1 { overflow-wrap: anywhere; }
.verdict { font-size: 20px; font-weight: 600; padding: 8px 12px; border-radius: 4px; }
.fail { background: var(--status-fail-bg); color: var(--status-fail-fg); }
.review { background: var(--status-review-bg); color: var(--status-review-fg); }
.preflight-only { background: var(--status-preflight-only-bg);
                  color: var(--status-preflight-only-fg); }
.label, .norender { padding: 8px 12px; border-left: 4px solid var(--data-caution);
                    background: var(--surface); }
.hash { overflow-wrap: anywhere; color: var(--text-muted); }
.norender { border-color: var(--data-negative); font-weight: 600; }
.checks { overflow-x: auto; }
table { border-collapse: collapse; margin: 12px 0; }
td, th { border: 1px solid var(--border); padding: 4px 8px; text-align: left;
         vertical-align: top; }
.views { display: flex; flex-wrap: wrap; gap: 12px; }
.views figure { margin: 0; }
.views img { max-width: 400px; width: 100%; border: 1px solid var(--border); }
.source pre { overflow-x: auto; padding: 8px 12px; background: var(--surface);
              border: 1px solid var(--border); }
"""


_ORBIT_STYLE = """
.orbit { margin: 16px 0; }
.orbit iframe { display: block; width: 100%; max-width: 800px; height: 60vh; min-height: 280px;
  max-height: 480px; border: 1px solid var(--border); background: var(--surface); }
.orbit iframe:not([src]) { display: none; }
"""


_INTENT_STYLE = """
.intent { overflow-x: auto; }
.intent caption { text-align: left; font-weight: 600; }
"""


def _style_elements(*, orbit: bool = False, intent: bool = False) -> str:
    """The unedited brand kit in its own `<style>`, then this report's rules in a second one.

    Two elements keep the kit byte-identical to the vendored file, keep the cascade order, and
    keep each stylesheet free of a repeated selector (the kit and `_STYLE` both set `:root`).
    """
    kit = _BRAND_CSS.read_text(encoding="utf-8")
    own = _STYLE + (_ORBIT_STYLE if orbit else "") + (_INTENT_STYLE if intent else "")
    return f"<style>{kit}</style><style>{own}</style>"


# `file://` has no HTTP, so the viewer's fetch() of the mesh cannot work there: only the PNGs.
_ORBIT_SCRIPT = (
    "(function(){var s=document.currentScript.parentNode,f=s.querySelector('iframe'),"
    "n=s.querySelector('.orbit-note');"
    "if(/^https?:$/.test(location.protocol)){f.src=f.getAttribute('data-src');n.hidden=true;}})();"
)


def _orbit_html() -> str:
    """The orbit embed: an aid beside the renders, with no verdict and no check results."""
    return (
        '<section class="orbit"><h2>Interactive orbit (an aid)</h2>'
        "<p>An aid for looking around the part: drag to rotate, scroll or pinch to zoom, "
        "double-click to reset. On touch screens, scroll beside the view. It is not a check "
        "and shows no verdict; the four views above are what a human decides from.</p>"
        '<iframe title="Interactive orbit of the part" loading="lazy" '
        'data-src="viewer/index.html?mesh=../mesh.stl&amp;orbit=1"></iframe>'
        '<p class="orbit-note">The orbit needs this page served over HTTP with JavaScript on. '
        "Opened from a file (file://), this report shows the four views only.</p>"
        f"<script>{_ORBIT_SCRIPT}</script></section>"
    )


def _intent_html(intent: Intent | None) -> str:
    """The claimed features as escaped text, for the human to look for in the renders."""
    if intent is None:
        return ""
    esc = html.escape
    rows = "".join(
        "<tr>"
        + "".join(f"<td>{esc(v)}</td>" for v in (f.name, f.kind, f.where, f.size, f.note))
        + "</tr>"
        for f in intent.features
    )
    return (
        '<section class="intent"><table>'
        "<caption>Claimed by the design, not checked</caption>"
        "<tr><th>Feature</th><th>Kind</th><th>Where</th><th>Size</th><th>Note</th></tr>"
        f"{rows}</table></section>"
    )


def _source_html(source: Path | None) -> str:
    """The design script as inert, escaped text — compare it with the renders by eye."""
    if source is None:
        return ""
    esc = html.escape
    text = source.read_text(errors="replace")
    return (
        f'<section class="source"><h2>Design source: {esc(source.name)}</h2>'
        "<p>The intent as written, for comparison with the renders. Not checked.</p>"
        f"<pre><code>{esc(text)}</code></pre></section>"
    )


def _as_html(report: Report, out_dir: Path, *, orbit: bool = False) -> str:
    esc = html.escape
    rows = "".join(
        f"<tr><td>{esc(c.name)}</td><td>{esc(c.status.value.upper())}</td>"
        f"<td>{esc(c.detail)}</td></tr>"
        for c in report.checks
    )
    views = "".join(
        f'<figure><img src="{esc(_rel(v.path, out_dir))}" alt="{esc(v.name)} view">'
        f"<figcaption>{esc(v.name)}</figcaption></figure>"
        for v in report.views
    )
    norender = (
        '<p class="norender">No render: the primary gate did not run, so a human cannot '
        "judge this part from this report. Set CAXGAUGE_POLYFETCH_DIR and re-run.</p>"
        if report.render_skipped
        else ""
    )
    return (
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>caxgauge: {esc(report.mesh.name)}</title>"
        f"{_style_elements(orbit=orbit, intent=report.intent is not None)}</head><body>"
        f"<h1>{esc(report.mesh.name)}</h1>"
        f"{_hash_html(report.mesh_sha256)}"
        f'<p class="verdict {report.verdict}">Verdict: {report.verdict}</p>'
        f'<p class="label">{esc(NECESSARY_NOT_SUFFICIENT)}</p>{norender}'
        f'<div class="views">{views}</div>{_intent_html(report.intent)}'
        f"{_orbit_html() if orbit else ''}"
        f"{_source_html(report.source)}"
        f'<div class="checks"><table><tr><th>Check</th><th>Status</th><th>Detail</th></tr>'
        f"{rows}</table></div>"
        "</body></html>\n"
    )
