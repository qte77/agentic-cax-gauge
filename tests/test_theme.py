"""THEME: brand tokens and dark mode for the report and the Pages index (plan 001 §5).

Green here is necessary, not sufficient: the dark scheme still needs a screenshot looked at by eye.
"""

import hashlib
import json
import re
from pathlib import Path

import pytest

# isort: split
import brand_kit_check as bkc

# isort: split
from caxgauge import report as report_mod
from caxgauge.report import build_report, write_report
from caxgauge.verify.types import (
    BrowserResult,
    CheckResult,
    PreflightResult,
    RenderResult,
    Status,
)

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / "src" / "caxgauge" / "brand"
SITE = ROOT / "site"
STATUSES = ("fail", "review", "preflight-only")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _record() -> dict[str, str]:
    return json.loads((BRAND / "kit.json").read_text(encoding="utf-8"))


def _chip_vars(css: str, dark: bool) -> dict[str, str]:
    """The `--status-*` custom properties of the light block, or of the dark media block."""
    if dark:
        block = re.search(r"prefers-color-scheme:\s*dark\)\s*\{(.*?\})\s*\}", css, re.S)
    else:
        block = re.search(r":root\s*\{(.*?)\}", css, re.S)
    assert block, "status variable block not found"
    return dict(re.findall(r"(--status-[a-z-]+):\s*(#[0-9a-fA-F]{6})", block.group(1)))


def _lum(hex_colour: str) -> float:
    channels = [int(hex_colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contrast(a: str, b: str) -> float:
    hi, lo = sorted((_lum(a), _lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


# -- the kit copy --


def test_kit_copy_matches_the_recorded_sha256():
    assert _sha(BRAND / "eyerest.css") == _record()["sha256"]


def test_the_site_links_the_packaged_kit_instead_of_copying_it():
    """The Pages upload action packs with `tar --dereference`: a link ships as a file."""
    css = SITE / "eyerest.css"
    assert css.is_symlink()
    assert css.resolve() == (BRAND / "eyerest.css").resolve()


def test_kit_copy_names_its_version():
    css = (BRAND / "eyerest.css").read_text(encoding="utf-8")
    assert bkc.parse_version(css) == tuple(int(p) for p in _record()["kit_version"].split("."))


# -- the report --


def test_report_style_inlines_the_kit_unedited():
    kit = (BRAND / "eyerest.css").read_text(encoding="utf-8")
    assert kit in report_mod._style_elements()


def test_report_style_has_no_hard_coded_colour_outside_status_chips():
    css = report_mod._STYLE
    outside = re.sub(r"--status-[a-z-]+:\s*#[0-9a-fA-F]{6}", "", css)
    assert not re.findall(r"#[0-9a-fA-F]{3,8}\b", outside)
    assert "var(--bg)" in css
    assert "var(--text)" in css


@pytest.mark.parametrize("dark", [False, True])
@pytest.mark.parametrize("status", STATUSES)
def test_each_status_chip_is_readable_in_both_schemes(status: str, dark: bool):
    chips = _chip_vars(report_mod._STYLE, dark)
    assert _contrast(chips[f"--status-{status}-bg"], chips[f"--status-{status}-fg"]) >= 4.5


def test_status_chips_set_their_own_text_colour():
    css = report_mod._STYLE
    for status in STATUSES:
        rule = re.search(rf"\.{status}\s*\{{([^}}]*)\}}", css)
        assert rule
        assert f"var(--status-{status}-fg)" in rule.group(1)


def test_style_block_has_dark_scheme_and_no_external_request():
    css = report_mod._style_elements()
    assert "prefers-color-scheme: dark" in css
    assert not re.search(r"https?://|@import|url\(", re.sub(r"/\*.*?\*/", "", css, flags=re.S))


def test_written_report_inlines_the_kit_in_one_file(tmp_path: Path):
    preflight = PreflightResult(checks=(CheckResult(name="bbox", status=Status.PASS, detail="ok"),))
    browser = BrowserResult(status=Status.SKIP, detail="polyfetch unavailable")
    render = RenderResult(status=Status.SKIP, detail="no render", requested_views=("iso",))
    report = build_report(Path("part.stl"), preflight, browser, render)
    _, html_path = write_report(report, tmp_path)
    page = html_path.read_text(encoding="utf-8")
    assert (BRAND / "eyerest.css").read_text(encoding="utf-8") in page
    assert "<link" not in page


# -- the Pages index --


_EXTERNAL = re.compile(r"https?://|//[A-Za-z0-9.-]+|@import", re.I)
_ALLOWED_LINKS = {
    "https://github.com/qte77/so101-biolab-automation",
    "https://github.com/qte77/agentic-cax-gauge",
    "https://github.com/qte77/ai-agents-research/tree/main/docs/non-cc/cax",
}


def test_index_links_the_kit_copy_and_ships_inter_only():
    page = (SITE / "index.html").read_text(encoding="utf-8")
    assert 'href="eyerest.css"' in page
    assert "@font-face" in page
    assert "fonts/Inter-Regular.woff2" in page
    assert "fonts/Inter-Bold.woff2" in page
    assert "fonts.css" not in page
    style = re.search(r"<style>(.*?)</style>", page, re.S)
    assert style
    assert not _EXTERNAL.search(re.sub(r"/\*.*?\*/", "", style.group(1), flags=re.S))
    # Outside <a href>, the page loads nothing from another host, in any quoting.
    loads = re.sub(r"<a\s[^>]*>", "", page)
    loads = re.sub(r"<style>.*?</style>", "", loads, flags=re.S)
    assert not _EXTERNAL.search(loads.replace("<!doctype html>", ""))
    hrefs = set(re.findall(r"<a\s[^>]*?href=[\"']?(https?://[^\"' >]+)", page))
    assert hrefs == _ALLOWED_LINKS
    for name in ("Inter-Regular.woff2", "Inter-Bold.woff2", "LICENSE.txt"):
        assert (SITE / "fonts" / name).is_file()


def _forced_dark_chip_vars(css: str) -> dict[str, str]:
    block = re.search(r':root\[data-theme="dark"\]\s*\{(.*?)\}', css, re.S)
    assert block, "forced-dark block not found"
    return dict(re.findall(r"(--status-[a-z-]+):\s*(#[0-9a-fA-F]{6})", block.group(1)))


def test_forced_dark_chips_equal_the_media_query_dark_chips():
    page = (SITE / "index.html").read_text(encoding="utf-8")
    for css in (report_mod._STYLE, page):
        assert _forced_dark_chip_vars(css) == _chip_vars(css, True)


def test_index_status_chips_match_the_report_in_both_schemes():
    page = (SITE / "index.html").read_text(encoding="utf-8")
    for dark in (False, True):
        assert _chip_vars(page, dark) == _chip_vars(report_mod._STYLE, dark)
    css = re.search(r"<style>(.*?)</style>", page, re.S)
    assert css
    rest = re.sub(r"--status-[a-z-]+:\s*#\w+", "", css.group(1))
    assert not re.findall(r"#[0-9a-fA-F]{3,8}\b", rest)


# -- the scheduled newer-kit check --

_CSS = "/*\n * kit version: {v} (brand/ui-kit/package.json)\n */\n:root {{ --bg: #fff; }}\n"
_REC = {
    "kit_version": "0.5.0",
    "kit_commit": "a" * 40,
    "sha256": hashlib.sha256(_CSS.format(v="0.5.0").encode()).hexdigest(),
}


def test_check_reports_nothing_when_version_and_bytes_match():
    assert bkc.compare(_REC, (_CSS.format(v="0.5.0")).encode(), "b" * 40) == ""


def test_check_reports_a_newer_version():
    out = bkc.compare(_REC, (_CSS.format(v="0.6.0")).encode(), "b" * 40)
    assert "0.6.0" in out
    assert "0.5.0" in out
    assert "b" * 40 in out


def test_check_reports_changed_bytes_at_the_same_version():
    out = bkc.compare(_REC, (_CSS.format(v="0.5.0") + "/* x */\n").encode(), "b" * 40)
    assert out
    assert "same version" in out


def test_check_rejects_an_older_or_unreadable_kit():
    with pytest.raises(ValueError, match="older"):
        bkc.compare(_REC, (_CSS.format(v="0.4.9")).encode(), "b" * 40)
    with pytest.raises(ValueError, match="kit version"):
        bkc.compare(_REC, b":root {}", "b" * 40)


def test_check_rejects_a_recorded_version_that_is_not_three_numeric_parts():
    for bad in ("0.5", "0.5.0.1", "v0.5.0", "0.5.x"):
        with pytest.raises(ValueError, match="recorded kit_version"):
            bkc.compare({**_REC, "kit_version": bad}, _CSS.format(v="0.5.0").encode(), "b" * 40)


def test_digest_is_of_the_raw_bytes_not_of_decoded_text():
    crlf = _CSS.format(v="0.5.0").replace("\n", "\r\n").encode()
    out = bkc.compare(_REC, crlf, "b" * 40)
    assert hashlib.sha256(crlf).hexdigest() in out


def test_main_exit_codes_and_report(tmp_path: Path):
    rec = tmp_path / "kit.json"
    rec.write_text(json.dumps(_REC))
    css = tmp_path / "kit.css"
    rep = tmp_path / "report.md"

    def run(text: str) -> int:
        css.write_bytes(text.encode())
        return bkc.main(
            [
                "--recorded",
                str(rec),
                "--kit-css",
                str(css),
                "--kit-commit",
                "b" * 40,
                "--report",
                str(rep),
            ]
        )

    assert run(_CSS.format(v="0.5.0")) == 0
    assert run(_CSS.format(v="0.6.0")) == 1
    assert rep.read_text(encoding="utf-8").strip()
    assert run(_CSS.format(v="0.4.0")) == 2
    assert run("") == 2


# -- the orbit embed (ORBIT's _ORBIT_STYLE) --


def test_orbit_style_uses_kit_tokens_so_it_follows_both_dark_mechanisms():
    css = report_mod._ORBIT_STYLE
    assert not re.findall(r"#[0-9a-fA-F]{3,8}\b", css)
    assert "var(--border)" in css
    assert "var(--surface)" in css
    kit = (BRAND / "eyerest.css").read_text(encoding="utf-8")
    # Both mechanisms redefine the tokens the embed reads.
    assert "prefers-color-scheme: dark" in kit
    assert ':root[data-theme="dark"]' in kit


def test_orbit_style_is_inlined_only_with_the_orbit_switch():
    assert report_mod._ORBIT_STYLE not in report_mod._style_elements()
    assert report_mod._ORBIT_STYLE in report_mod._style_elements(orbit=True)


# -- one stylesheet per <style> element (CodeFactor's stylelint flags a repeated selector) --


def _top_level_selectors(css: str) -> list[str]:
    """Selectors of the rules outside any at-rule, in order."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    found: list[str] = []
    depth = 0
    start = 0
    for i, ch in enumerate(css):
        if ch == "{":
            if depth == 0:
                head = " ".join(css[start:i].split())
                if not head.startswith("@"):
                    found.append(head)
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                start = i + 1
    return found


def _repeats(page: str) -> list[str]:
    out: list[str] = []
    for style in re.findall(r"<style>(.*?)</style>", page, re.S):
        sels = _top_level_selectors(style)
        out += [s for s in sels if sels.count(s) > 1]
    return out


def _generated_report(tmp_path: Path, orbit: bool) -> str:
    preflight = PreflightResult(checks=(CheckResult(name="bbox", status=Status.PASS, detail="ok"),))
    browser = BrowserResult(status=Status.SKIP, detail="polyfetch unavailable")
    render = RenderResult(status=Status.SKIP, detail="no render", requested_views=("iso",))
    mesh = tmp_path / "part.stl"
    mesh.write_bytes(b"solid x\nendsolid x\n")
    out = tmp_path / "out"
    report = build_report(mesh, preflight, browser, render)
    _, html_path = write_report(report, out, orbit=orbit)
    return html_path.read_text(encoding="utf-8")


@pytest.mark.parametrize("orbit", [False, True])
def test_no_selector_repeats_within_one_style_element(tmp_path: Path, orbit: bool):
    assert _repeats(_generated_report(tmp_path, orbit)) == []


def test_the_kit_is_its_own_style_element_and_comes_first(tmp_path: Path):
    page = _generated_report(tmp_path, orbit=True)
    kit = (BRAND / "eyerest.css").read_text(encoding="utf-8")
    styles = re.findall(r"<style>(.*?)</style>", page, re.S)
    assert styles[0] == kit
    assert report_mod._ORBIT_STYLE in styles[1]


def test_the_repeat_finder_catches_a_repeat():
    assert _repeats("<style>:root{a:b} body{c:d} :root{e:f}</style>") == [":root", ":root"]


def test_index_style_has_no_repeated_selector():
    assert _repeats((SITE / "index.html").read_text(encoding="utf-8")) == []
