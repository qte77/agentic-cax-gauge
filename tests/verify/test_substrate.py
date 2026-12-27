"""Shared wave-2 substrate: serving the viewer + mesh, locating polyfetch (plan §7.1, §9)."""

import http.client
import urllib.parse
from pathlib import Path

import pytest

import caxgauge
from caxgauge.verify.substrate import POLYFETCH_ENV, VIEWER_DIR, polyfetch_dir, serve_viewer

FIXTURE = Path(__file__).parent.parent / "fixtures" / "good.stl"


def _get(url: str) -> bytes:
    """GET over plain HTTP only (no `file:`/custom schemes, unlike `urlopen`)."""
    parts = urllib.parse.urlsplit(url)
    conn = http.client.HTTPConnection(parts.netloc, timeout=5)
    try:
        conn.request("GET", f"{parts.path}?{parts.query}" if parts.query else parts.path)
        return conn.getresponse().read()
    finally:
        conn.close()


def test_viewer_ships_inside_the_package():
    # A consumer installing caxgauge gets only the package directory; the viewer must be in it.
    package_dir = Path(caxgauge.__file__).resolve().parent
    assert VIEWER_DIR.is_relative_to(package_dir)
    assert (VIEWER_DIR / "index.html").is_file()


def test_serves_viewer_and_mesh_same_origin():
    with serve_viewer(FIXTURE) as viewer:
        assert viewer.base.startswith("http://127.0.0.1:")
        assert b"STLLoader" in _get(f"{viewer.base}/viewer/index.html")
        assert _get(f"{viewer.base}/mesh.stl") == FIXTURE.read_bytes()


def test_page_url_carries_mesh_view_and_size():
    with serve_viewer(FIXTURE) as viewer:
        url = viewer.page_url("top", width=640, height=480)
    assert url.startswith(viewer.base)
    assert "mesh=" in url
    assert "view=top" in url
    assert "w=640" in url
    assert "h=480" in url


def test_page_url_carries_a_section_and_leaves_the_view_to_the_viewer():
    with serve_viewer(FIXTURE) as viewer:
        url = viewer.page_url(None, section="x@-12.5")
    query = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
    assert query["section"] == ["x@-12.5"]
    assert "view" not in query


def test_page_url_without_section_has_no_section_key():
    with serve_viewer(FIXTURE) as viewer:
        url = viewer.page_url("top")
    assert "section" not in url


def test_server_stops_on_exit():
    with serve_viewer(FIXTURE) as viewer:
        base = viewer.base
    with pytest.raises(ConnectionRefusedError):
        _get(f"{base}/mesh.stl")


def test_polyfetch_dir_unset_is_none(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv(POLYFETCH_ENV, raising=False)
    assert polyfetch_dir() is None


def test_polyfetch_dir_missing_path_is_none(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.setenv(POLYFETCH_ENV, str(tmp_path / "absent"))
    assert polyfetch_dir() is None


def test_polyfetch_dir_existing_path(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    monkeypatch.setenv(POLYFETCH_ENV, str(tmp_path))
    assert polyfetch_dir() == tmp_path
