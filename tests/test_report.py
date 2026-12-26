"""Report: one human review artifact per part (plan §7.1 wave 3). Green is never "verified"."""

import hashlib
import json
import re
from pathlib import Path

import pytest

from caxgauge import report as report_module
from caxgauge.intent import Intent, load_intent
from caxgauge.report import build_report, write_report
from caxgauge.verify.types import (
    NECESSARY_NOT_SUFFICIENT,
    BrowserResult,
    CheckResult,
    PreflightResult,
    RenderedView,
    RenderResult,
    Status,
)

MESH = Path("part.stl")


def _preflight(*checks: tuple[str, Status, str]) -> PreflightResult:
    return PreflightResult(
        checks=tuple(CheckResult(name=n, status=s, detail=d) for n, s, d in checks)
    )


def _render(tmp_path: Path) -> RenderResult:
    views = tuple(RenderedView(name=v, path=tmp_path / f"part-{v}.png") for v in ("front", "iso"))
    return RenderResult(
        status=Status.PASS, detail="2 view(s)", requested_views=("front", "iso"), views=views
    )


_BROWSER_OK = BrowserResult(status=Status.PASS, detail="rendered")
_ALL_PASS = _preflight(
    ("watertight", Status.PASS, "closed"),
    ("bbox", Status.PASS, "fits"),
)


def test_no_failure_means_human_review_never_pass(tmp_path: Path):
    report = build_report(MESH, _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    assert report.verdict == "review"


def test_any_failed_check_makes_the_verdict_fail(tmp_path: Path):
    preflight = _preflight(("watertight", Status.FAIL, "open edges"))
    assert build_report(MESH, preflight, _BROWSER_OK, _render(tmp_path)).verdict == "fail"
    browser = BrowserResult(status=Status.FAIL, detail="data-state=error")
    assert build_report(MESH, _ALL_PASS, browser, _render(tmp_path)).verdict == "fail"
    render = RenderResult(status=Status.FAIL, detail="iso: exit 1", requested_views=("iso",))
    assert build_report(MESH, _ALL_PASS, _BROWSER_OK, render).verdict == "fail"


def test_written_report_carries_label_and_never_says_verified(tmp_path: Path):
    report = build_report(MESH, _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    json_path, html_path = write_report(report, tmp_path)
    for path in (json_path, html_path):
        text = path.read_text()
        assert NECESSARY_NOT_SUFFICIENT in text
        assert "verified" not in text.lower()


def test_report_names_the_bounds_that_were_not_supplied(tmp_path: Path):
    preflight = _preflight(
        ("watertight", Status.PASS, "closed"),
        ("bbox", Status.SKIP, "no --envelope given"),
        ("volume", Status.SKIP, "no --volume-band given"),
    )
    report = build_report(MESH, preflight, _BROWSER_OK, _render(tmp_path))
    data = json.loads(write_report(report, tmp_path)[0].read_text())
    assert data["skipped"] == ["bbox", "volume"]
    html = (tmp_path / "report.html").read_text()
    assert "--envelope" in html
    assert "--volume-band" in html


_NO_RENDER = RenderResult(
    status=Status.SKIP, detail="no render: polyfetch unavailable", requested_views=("iso",)
)
_NO_BROWSER = BrowserResult(status=Status.SKIP, detail="polyfetch unavailable")


def test_without_a_render_the_verdict_is_preflight_only_never_review(tmp_path: Path):
    # `review` means "a human looks at the render and decides"; with no render there is nothing
    # to look at, so the run must not borrow that name (plan §5: preflight alone is not a gate).
    report = build_report(MESH, _ALL_PASS, _NO_BROWSER, _NO_RENDER)
    assert report.verdict == "preflight-only"
    json_path, html_path = write_report(report, tmp_path)
    assert json.loads(json_path.read_text())["verdict"] == "preflight-only"
    html = html_path.read_text()
    assert "Verdict: preflight-only" in html
    assert "No render" in html


def test_a_failed_check_still_fails_without_a_render():
    preflight = _preflight(("watertight", Status.FAIL, "open edges"))
    assert build_report(MESH, preflight, _NO_BROWSER, _NO_RENDER).verdict == "fail"


def test_html_shows_each_view_by_relative_path(tmp_path: Path):
    report = build_report(MESH, _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    html = write_report(report, tmp_path)[1].read_text()
    assert 'src="part-front.png"' in html
    assert 'src="part-iso.png"' in html


def test_html_is_readable_on_a_phone(tmp_path: Path):
    # Without a viewport meta tag, mobile browsers lay the page out at desktop width and shrink it.
    report = build_report(MESH, _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    html = write_report(report, tmp_path)[1].read_text()
    assert '<meta name="viewport" content="width=device-width, initial-scale=1">' in html


def test_html_escapes_check_details(tmp_path: Path):
    preflight = _preflight(("watertight", Status.FAIL, "<script>alert(1)</script>"))
    report = build_report(MESH, preflight, _BROWSER_OK, _render(tmp_path))
    html = write_report(report, tmp_path)[1].read_text()
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


def test_design_source_is_shown_escaped_for_comparison_with_the_renders(tmp_path: Path):
    # The so101 review found four design defects only by reading the CAD script next to the
    # renders; the report has to carry that script, inert (never executed or rendered as HTML).
    source = tmp_path / "part.py"
    source.write_text('cut = Box(12, 8, 18)  # "<b>ejector</b>"\n')
    report = build_report(MESH, _ALL_PASS, _BROWSER_OK, _render(tmp_path), source=source)
    json_path, html_path = write_report(report, tmp_path)
    html = html_path.read_text()
    assert "cut = Box(12, 8, 18)" in html
    assert "<b>ejector</b>" not in html
    assert "&lt;b&gt;ejector&lt;/b&gt;" in html
    assert html.index("part-iso.png") < html.index("cut = Box")  # renders first, then intent
    assert json.loads(json_path.read_text())["source"] == source.as_posix()
    assert report.verdict == "review"  # informs the human; never a check, never gates


def test_without_a_design_source_the_report_has_no_source_section(tmp_path: Path):
    report = build_report(MESH, _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    json_path, html_path = write_report(report, tmp_path)
    assert json.loads(json_path.read_text())["source"] is None
    assert "Design source" not in html_path.read_text()


def test_json_lists_every_check_with_its_status(tmp_path: Path):
    report = build_report(MESH, _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    data = json.loads(write_report(report, tmp_path)[0].read_text())
    assert data["verdict"] == "review"
    assert data["mesh"] == "part.stl"
    assert [(c["name"], c["status"]) for c in data["checks"]] == [
        ("watertight", "pass"),
        ("bbox", "pass"),
        ("browser_load", "pass"),
        ("render", "pass"),
    ]


# MARK: orbit (opt-in interactive embed)


def _mesh_file(tmp_path: Path) -> Path:
    mesh = tmp_path / "in" / "part.stl"
    mesh.parent.mkdir()
    mesh.write_bytes(b"solid x\nendsolid x\n")
    return mesh


def test_without_orbit_the_output_is_exactly_the_old_one(tmp_path: Path):
    report = build_report(_mesh_file(tmp_path), _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    out = tmp_path / "out"
    write_report(report, out)
    assert sorted(p.name for p in out.iterdir()) == ["report.html", "report.json"]
    assert "iframe" not in (out / "report.html").read_text()


def test_orbit_copies_viewer_and_mesh_beside_the_report(tmp_path: Path):
    mesh = _mesh_file(tmp_path)
    report = build_report(mesh, _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    out = tmp_path / "out"
    write_report(report, out, orbit=True)
    assert (out / "viewer" / "index.html").is_file()
    assert (out / "viewer" / "vendor" / "three.module.js").is_file()
    assert (out / "viewer" / "vendor" / "LICENSE").is_file()  # the licence travels with the code
    assert (out / "mesh.stl").read_bytes() == mesh.read_bytes()


def test_orbit_embeds_a_labelled_aid_and_changes_neither_verdict_nor_json(tmp_path: Path):
    report = build_report(_mesh_file(tmp_path), _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    plain, with_orbit = tmp_path / "plain", tmp_path / "orbit"
    write_report(report, plain)
    write_report(report, with_orbit, orbit=True)
    assert (plain / "report.json").read_text() == (with_orbit / "report.json").read_text()
    html = (with_orbit / "report.html").read_text()
    assert "Verdict: review" in html
    assert 'part-iso.png"' in html  # the four-PNG gate is still there
    section = html[html.index('<section class="orbit"') :].split("</section>")[0]
    assert "viewer/index.html?mesh=../mesh.stl&amp;orbit=1" in section
    assert "aid" in section.lower()
    assert "scroll beside the view" in section
    assert 'loading="lazy"' in section
    assert "file://" in section  # says what a file:// open shows
    for forbidden in ("Verdict", "watertight", "PASS", "FAIL", "verified"):
        assert forbidden not in section
    assert html.index("part-iso.png") < html.index('<section class="orbit"')  # PNGs come first


def test_orbit_makes_no_third_party_request(tmp_path: Path):
    report = build_report(_mesh_file(tmp_path), _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    write_report(report, tmp_path / "out", orbit=True)
    html = (tmp_path / "out" / "report.html").read_text()
    assert "http://" not in html
    assert "https://" not in html
    assert "//cdn" not in html


def test_orbit_style_is_its_own_light_only_constant():
    from caxgauge import report as report_module

    style = report_module._ORBIT_STYLE
    assert ".orbit" in style
    assert "prefers-color-scheme" not in style  # THEME adds the dark variant


def test_orbit_with_a_mesh_already_beside_the_report_does_not_crash(tmp_path: Path):
    out = tmp_path / "out"
    out.mkdir()
    mesh = out / "mesh.stl"
    mesh.write_bytes(b"solid x\nendsolid x\n")
    report = build_report(mesh, _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    write_report(report, out, orbit=True)
    assert mesh.read_bytes() == b"solid x\nendsolid x\n"


def test_orbit_mesh_url_resolves_from_the_viewer_page_to_the_copied_mesh(tmp_path: Path):
    # The viewer fetch()es `mesh` relative to the viewer page (`viewer/index.html`), not to
    # the report: a bare `mesh.stl` there 404s (seen in release_smoke on the real site).
    import html as html_module
    import re
    import urllib.parse

    report = build_report(_mesh_file(tmp_path), _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    out = tmp_path / "out"
    write_report(report, out, orbit=True)
    src = re.search(r'data-src="([^"]+)"', (out / "report.html").read_text())
    assert src
    page = urllib.parse.urlsplit(html_module.unescape(src.group(1)))
    mesh_ref = urllib.parse.parse_qs(page.query)["mesh"][0]
    resolved = urllib.parse.urljoin(f"http://x/{page.path}", mesh_ref)
    assert resolved == "http://x/mesh.stl"
    assert (out / "mesh.stl").is_file()


# MARK: mesh SHA-256 (file identity, never a correctness claim)


def _sha(mesh: Path) -> str:
    return hashlib.sha256(mesh.read_bytes()).hexdigest()


def test_hash_in_json_and_html_equals_the_sha256_of_the_mesh_bytes(tmp_path: Path):
    mesh = _mesh_file(tmp_path)
    report = build_report(mesh, _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    json_path, html_path = write_report(report, tmp_path / "out")
    expected = _sha(mesh)
    assert json.loads(json_path.read_text())["mesh_sha256"] == expected
    assert expected in html_path.read_text()


def test_changing_one_byte_changes_the_hash(tmp_path: Path):
    mesh = _mesh_file(tmp_path)
    before = build_report(mesh, _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    data = bytearray(mesh.read_bytes())
    data[-2] ^= 0x01
    mesh.write_bytes(bytes(data))
    after = build_report(mesh, _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    assert before.mesh_sha256 != after.mesh_sha256
    assert after.mesh_sha256 == _sha(mesh)


def test_html_labels_the_hash_as_file_identity_only(tmp_path: Path):
    report = build_report(_mesh_file(tmp_path), _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    text = write_report(report, tmp_path / "out")[1].read_text()
    assert "SHA-256" in text
    assert "not a correctness" in text
    assert "verified" not in text.lower()


def test_an_unreadable_mesh_path_records_no_hash_rather_than_a_fake_one(tmp_path: Path):
    report = build_report(MESH, _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    json_path, html_path = write_report(report, tmp_path)
    assert json.loads(json_path.read_text())["mesh_sha256"] is None
    assert "not available" in html_path.read_text()


# MARK: intent (the design's claimed features, listed, never checked)


def _intent(tmp_path: Path, **feature: str) -> Intent:
    path = tmp_path / "part.intent.json"
    path.write_text(json.dumps({"features": [feature or {"name": "barrel bore"}]}))
    return load_intent(path)


def test_intent_table_follows_the_views_and_json_carries_only_what_the_file_says(tmp_path: Path):
    intent = _intent(tmp_path, name="barrel bore", size="20.6 mm")
    report = build_report(
        _mesh_file(tmp_path), _ALL_PASS, _BROWSER_OK, _render(tmp_path), intent=intent
    )
    out = tmp_path / "out"
    json_path, html_path = write_report(report, out, orbit=True)
    assert json.loads(json_path.read_text())["intent"] == {
        "features": [{"name": "barrel bore", "size": "20.6 mm"}]
    }
    text = html_path.read_text()
    section = text[text.index('<section class="intent"') :].split("</section>")[0]
    assert "Claimed by the design, not checked" in section
    assert "barrel bore" in section
    assert "20.6 mm" in section
    assert "None" not in section
    for forbidden in ("Verdict", "PASS", "FAIL", "verified"):
        assert forbidden not in section
    assert (
        text.index("part-iso.png")
        < text.index('<section class="intent"')
        < text.index('<section class="orbit"')
    )


def test_every_intent_field_is_escaped(tmp_path: Path):
    fields = ("name", "kind", "where", "size", "note")
    intent = _intent(tmp_path, **{f: f"<script>{f}</script>" for f in fields})
    report = build_report(MESH, _ALL_PASS, _BROWSER_OK, _render(tmp_path), intent=intent)
    text = write_report(report, tmp_path)[1].read_text()
    assert "<script>" not in text
    for field in fields:
        assert f"&lt;script&gt;{field}&lt;/script&gt;" in text


@pytest.mark.parametrize(
    ("preflight", "browser", "render_skipped", "verdict"),
    [
        (_ALL_PASS, _BROWSER_OK, False, "review"),
        (_preflight(("watertight", Status.FAIL, "open")), _BROWSER_OK, False, "fail"),
        (_ALL_PASS, _NO_BROWSER, True, "preflight-only"),
    ],
)
def test_intent_never_touches_the_verdict(
    tmp_path: Path,
    preflight: PreflightResult,
    browser: BrowserResult,
    render_skipped: bool,
    verdict: str,
):
    render = _NO_RENDER if render_skipped else _render(tmp_path)
    plain = build_report(MESH, preflight, browser, render)
    claimed = build_report(MESH, preflight, browser, render, intent=_intent(tmp_path))
    assert plain.verdict == claimed.verdict == verdict
    assert plain.checks == claimed.checks


def test_without_intent_the_output_is_exactly_the_old_one(tmp_path: Path):
    mesh = _mesh_file(tmp_path)
    plain = build_report(mesh, _ALL_PASS, _BROWSER_OK, _render(tmp_path))
    claimed = build_report(
        mesh, _ALL_PASS, _BROWSER_OK, _render(tmp_path), intent=_intent(tmp_path)
    )
    plain_json, plain_html = write_report(plain, tmp_path / "plain")
    claimed_json, claimed_html = write_report(claimed, tmp_path / "claimed")

    data = json.loads(claimed_json.read_text())
    del data["intent"]  # KeyError if the claims never reached the JSON
    assert json.dumps(data, indent=2) + "\n" == plain_json.read_text()

    # Removing the intent section and its CSS from the page leaves the plain page, byte for byte.
    stripped, sections = re.subn(
        r'<section class="intent">.*?</section>', "", claimed_html.read_text(), flags=re.DOTALL
    )
    assert sections == 1
    assert report_module._INTENT_STYLE in stripped
    assert stripped.replace(report_module._INTENT_STYLE, "") == plain_html.read_text()
