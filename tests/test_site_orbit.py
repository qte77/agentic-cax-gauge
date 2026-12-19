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


def _orbit_reports() -> list[Path]:
    return sorted(p for p in SITE.glob("*/report.html") if _MESH_REF.search(p.read_text("utf-8")))


def _ignored(path: Path) -> bool:
    git = shutil.which("git")
    assert git, "git is needed to ask whether a site file is ignored"
    rc = subprocess.run(
        [git, "-C", str(ROOT), "check-ignore", "-q", str(path.relative_to(ROOT))],
        check=False,
    ).returncode
    return rc == 0


def test_some_sample_report_embeds_an_orbit() -> None:
    assert _orbit_reports(), "no site/*/report.html embeds the orbit; the checks below test nothing"


@pytest.mark.parametrize("report", _orbit_reports(), ids=lambda p: p.parent.name)
def test_each_orbit_mesh_ships_with_its_report(report: Path) -> None:
    ref = _MESH_REF.search(report.read_text("utf-8"))
    assert ref is not None
    mesh = (report.parent / "viewer" / ref.group(1)).resolve()
    assert mesh.is_file(), f"{mesh.relative_to(ROOT)} is missing"
    assert not _ignored(mesh), f"git ignores {mesh.relative_to(ROOT)}, so Pages never gets it"
    assert not _ignored(report.parent / "viewer" / "index.html")
