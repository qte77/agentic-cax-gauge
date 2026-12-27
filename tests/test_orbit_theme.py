"""The orbit canvas follows the page's theme; the render gate's viewer does not.

Green here is necessary, not sufficient: the dark canvas still needs a screenshot looked at by eye.
Needs `CAXGAUGE_POLYFETCH_DIR` with Chromium: `pytest -m browser`.
"""

import functools
import http.server
import json
import os
import shutil
import subprocess
import threading
from collections.abc import Iterator
from pathlib import Path

import pytest

from caxgauge.report import build_report, write_report
from caxgauge.verify.substrate import POLYFETCH_ENV, polyfetch_dir
from caxgauge.verify.types import (
    BrowserResult,
    CheckResult,
    PreflightResult,
    RenderResult,
    Status,
)

ROOT = Path(__file__).resolve().parents[1]
PROBE = ROOT / "tests" / "orbit_theme_probe.py"
FIXTURE = ROOT / "tests" / "fixtures" / "good.stl"
SHOTS = os.environ.get("CAXGAUGE_ORBIT_SHOTS")

LIGHT = "light"
DARK = "dark"
# Case name -> the canvas background it must show.
EXPECTED = {
    "dark-scheme": DARK,
    "dark-scheme-attr-light": LIGHT,
    "dark-scheme-attr-dark": DARK,
    "dark-scheme-then-light": LIGHT,
    "light-scheme": LIGHT,
    "light-scheme-attr-dark": DARK,
    "light-scheme-attr-light": LIGHT,
    "light-scheme-then-dark": DARK,
    "gate-viewer-dark-scheme": LIGHT,
}


def _tone(rgb: list[int] | str | None) -> str:
    if not isinstance(rgb, list):
        return f"not read: {rgb}"
    return DARK if sum(rgb) / 3 < 100 else LIGHT if sum(rgb) / 3 > 180 else f"mid {rgb}"


@pytest.fixture
def served(tmp_path: Path) -> Iterator[str]:
    preflight = PreflightResult(checks=(CheckResult(name="bbox", status=Status.PASS, detail="ok"),))
    browser = BrowserResult(status=Status.SKIP, detail="polyfetch unavailable")
    render = RenderResult(status=Status.SKIP, detail="no render", requested_views=("iso",))
    mesh = tmp_path / "part.stl"
    shutil.copy(FIXTURE, mesh)
    out = tmp_path / "out"
    write_report(build_report(mesh, preflight, browser, render), out, orbit=True)
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(out))
    handler.log_message = lambda *a, **k: None  # type: ignore[attr-defined]
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


@pytest.mark.browser
def test_orbit_canvas_follows_the_page_theme(served: str, tmp_path: Path):
    uv, polyfetch = shutil.which("uv"), polyfetch_dir()
    if not (uv and polyfetch):
        pytest.skip(f"needs uv and {POLYFETCH_ENV}")
    shots = Path(SHOTS) if SHOTS else tmp_path / "shots"
    shots.mkdir(parents=True, exist_ok=True)
    config = {
        "report": f"{served}/report.html",
        "viewer": f"{served}/viewer/index.html?mesh=../mesh.stl",
        "shots": str(shots),
    }
    env = {
        k: v for k, v in os.environ.items() if k not in ("UV_PROJECT_ENVIRONMENT", "VIRTUAL_ENV")
    }
    proc = subprocess.run(
        [uv, "run", "--directory", str(polyfetch), "python", str(PROBE), json.dumps(config)],
        capture_output=True,
        text=True,
        timeout=240,
        check=False,
        env=env,
    )
    assert proc.returncode == 0, proc.stderr[-2000:]
    cases = json.loads(proc.stdout.strip().splitlines()[-1])["cases"]
    seen = {name: _tone(cases.get(name)) for name in EXPECTED}
    assert seen == EXPECTED, cases
