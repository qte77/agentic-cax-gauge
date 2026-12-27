"""The published sample reports must carry what their orbit loads.

Pages deploys the committed `site/` as it is (`.github/workflows/pages.yml`), so a file the
orbit needs but git ignores is a 404 on the live site even when a local `make site` drew it.
"""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
_MESH_REF = re.compile(r"viewer/index\.html\?mesh=([^&\"']+)")


def _reports() -> list[Path]:
    return sorted([*SITE.glob("*/report.html"), *SITE.glob("m3/*/report.html")])


def _orbit_reports() -> list[Path]:
    return [p for p in _reports() if _MESH_REF.search(p.read_text("utf-8"))]


def _tracked(path: Path) -> bool:
    """Whether git tracks `path`: Pages gets only what is committed."""
    git = shutil.which("git")
    assert git, "git is needed to ask whether a site file is committed"
    rc = subprocess.run(
        [git, "-C", str(ROOT), "ls-files", "--error-unmatch", str(path.relative_to(ROOT))],
        capture_output=True,
        check=False,
    ).returncode
    return rc == 0


def test_some_sample_report_embeds_an_orbit() -> None:
    assert _orbit_reports(), "no site/*/report.html embeds the orbit; the checks below test nothing"


def test_every_m3_report_embeds_an_orbit() -> None:
    m3 = sorted(SITE.glob("m3/*/report.html"))
    assert m3, "no site/m3/*/report.html to check"
    plain = [p.parent.name for p in m3 if not _MESH_REF.search(p.read_text("utf-8"))]
    assert not plain, f"M3 reports without an orbit embed: {plain}"


@pytest.mark.parametrize("report", _orbit_reports(), ids=lambda p: p.parent.name)
def test_each_orbit_mesh_ships_with_its_report(report: Path) -> None:
    ref = _MESH_REF.search(report.read_text("utf-8"))
    assert ref is not None
    mesh = (report.parent / "viewer" / ref.group(1)).resolve()
    assert mesh.is_file(), f"{mesh.relative_to(ROOT)} is missing"
    assert _tracked(mesh), f"git does not track {mesh.relative_to(ROOT)}, so Pages never gets it"
    assert _tracked(report.parent / "viewer" / "index.html")


@pytest.mark.parametrize("report", _orbit_reports(), ids=lambda p: p.parent.name)
def test_each_published_viewer_is_the_packaged_one(report: Path) -> None:
    """A sample's committed viewer is what `caxgauge check --orbit` copies today."""
    packaged = ROOT / "src" / "caxgauge" / "viewer" / "index.html"
    assert (report.parent / "viewer" / "index.html").read_bytes() == packaged.read_bytes(), (
        f"{report.parent.name}: re-copy src/caxgauge/viewer/index.html"
    )
