"""In-clone probe for `tests/test_orbit_theme.py`: read the orbit canvas background per theme.

Runs under polyfetch's own interpreter (`uv run --directory <polyfetch> python <this file>
<config-json>`), so it imports only the standard library plus `polyfetch_scrape`. It measures
and never decides: the test does.

Config: `{"report": url of a report with an orbit embed, "viewer": url of the viewer in
render-gate mode (no `orbit=1`), "shots": directory for screenshots}`. Prints one JSON object
`{"cases": {name: [r, g, b] or an error text}}`: the canvas corner pixel (the background;
the part sits in the middle).
"""

import json
import sys
import time
from collections.abc import Callable
from typing import Any

from polyfetch_scrape import render_session

# `readPixels` on the viewer's own context (preserveDrawingBuffer is on). Row 0 is the bottom
# edge; the corner is background either way.
_CORNER = """async (inFrame) => {
  // Looked up on every try: the frame holds an empty document until it has navigated.
  const find = () => inFrame ? document.querySelector("iframe").contentDocument : document;
  const ready = (d) => d && d.body && d.body.getAttribute("data-state");
  for (let i = 0; i < 100 && !ready(find()); i++) {
    await new Promise((r) => setTimeout(r, 100));
  }
  const doc = find();
  const gl = doc.querySelector("canvas").getContext("webgl2")
    || doc.querySelector("canvas").getContext("webgl");
  const px = new Uint8Array(4);
  gl.readPixels(2, 2, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
  return [px[0], px[1], px[2]];
}"""

_SET_THEME = """(theme) => {
  if (theme) document.documentElement.setAttribute("data-theme", theme);
  else document.documentElement.removeAttribute("data-theme");
}"""


def _settle() -> None:
    time.sleep(0.5)  # two animation frames and a render, with room to spare


def _read(evaluate: Callable[..., Any], in_frame: bool) -> list[int] | str:
    try:
        return evaluate(_CORNER, in_frame)
    except Exception as exc:  # reported per case, which the test fails on
        return f"{type(exc).__name__}: {exc}"


def _report_cases(url: str, scheme: str, shots: str) -> dict[str, Any]:
    cases: dict[str, Any] = {}
    with render_session(url, wait_until="load", timeout=30, color_scheme=scheme) as session:
        cases[f"{scheme}-scheme"] = _read(session.page.evaluate, True)
        session.page.screenshot(path=f"{shots}/orbit-{scheme}.png", full_page=True)
        # The page's own theme attribute wins over the system scheme, and is followed live.
        other = "light" if scheme == "dark" else "dark"
        session.page.evaluate(_SET_THEME, other)
        _settle()
        cases[f"{scheme}-scheme-attr-{other}"] = _read(session.page.evaluate, True)
        session.page.evaluate(_SET_THEME, scheme)
        _settle()
        cases[f"{scheme}-scheme-attr-{scheme}"] = _read(session.page.evaluate, True)
        # The system scheme changes while the page is open.
        session.page.evaluate(_SET_THEME, None)
        session.page.emulate_media(color_scheme=other)
        _settle()
        cases[f"{scheme}-scheme-then-{other}"] = _read(session.page.evaluate, True)
    return cases


def main() -> None:
    """Parse the JSON config from `argv[1]`, measure every case, print one JSON object."""
    config = json.loads(sys.argv[1])
    cases: dict[str, Any] = {}
    for scheme in ("dark", "light"):
        cases.update(_report_cases(config["report"], scheme, config["shots"]))
    # The render gate's pages stay light under a dark scheme: deterministic, not themed.
    with render_session(
        config["viewer"], wait_until="load", timeout=30, color_scheme="dark"
    ) as session:
        cases["gate-viewer-dark-scheme"] = _read(session.page.evaluate, False)
    print(json.dumps({"cases": cases}))


if __name__ == "__main__":
    main()
