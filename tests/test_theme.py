"""THEME: brand tokens and dark mode for the report and the Pages index (plan 001 §5).

Green here is necessary, not sufficient: the dark scheme still needs a screenshot looked at by eye.
"""

import hashlib
import json
import re
from pathlib import Path

import pytest

import brand_kit_check as bkc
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
    return json.loads((BRAND / "kit.json").read_text())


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


# -- the kit copies --


def test_kit_copies_match_the_recorded_sha256():
    rec = _record()["sha256"]
    assert _sha(BRAND / "eyerest.css") == rec
    assert _sha(SITE / "eyerest.css") == rec


def test_kit_copies_are_byte_identical_and_name_their_version():
    assert (BRAND / "eyerest.css").read_bytes() == (SITE / "eyerest.css").read_bytes()
    css = (BRAND / "eyerest.css").read_text()
    assert bkc.parse_version(css) == tuple(int(p) for p in _record()["kit_version"].split("."))


# -- the report --


def test_report_style_inlines_the_kit_unedited():
    kit = (BRAND / "eyerest.css").read_text()
    assert kit in report_mod._style_block()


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
    css = report_mod._style_block()
    assert "prefers-color-scheme: dark" in css
    assert not re.search(r"https?://|@import|url\(", re.sub(r"/\*.*?\*/", "", css, flags=re.S))


def test_written_report_inlines_the_kit_in_one_file(tmp_path: Path):
    preflight = PreflightResult(checks=(CheckResult(name="bbox", status=Status.PASS, detail="ok"),))
    browser = BrowserResult(status=Status.SKIP, detail="polyfetch unavailable")
    render = RenderResult(status=Status.SKIP, detail="no render", requested_views=("iso",))
    report = build_report(Path("part.stl"), preflight, browser, render)
    _, html_path = write_report(report, tmp_path)
    page = html_path.read_text()
    assert (BRAND / "eyerest.css").read_text() in page
    assert "<link" not in page


# -- the Pages index --


def test_index_links_the_kit_copy_and_ships_inter_only():
    page = (SITE / "index.html").read_text()
    assert 'href="eyerest.css"' in page
    assert "@font-face" in page
    assert "fonts/Inter-Regular.woff2" in page
    assert "fonts/Inter-Bold.woff2" in page
    assert "fonts.css" not in page
    assert not re.search(r"(?:src|href)=\"https?://(?!github\.com)", page)
    for name in ("Inter-Regular.woff2", "Inter-Bold.woff2", "LICENSE.txt"):
        assert (SITE / "fonts" / name).is_file()


def test_index_status_chips_match_the_report_in_both_schemes():
    page = (SITE / "index.html").read_text()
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
    assert bkc.compare(_REC, _CSS.format(v="0.5.0"), "b" * 40) == ""


def test_check_reports_a_newer_version():
    out = bkc.compare(_REC, _CSS.format(v="0.6.0"), "b" * 40)
    assert "0.6.0" in out
    assert "0.5.0" in out
    assert "b" * 40 in out


def test_check_reports_changed_bytes_at_the_same_version():
    out = bkc.compare(_REC, _CSS.format(v="0.5.0") + "/* x */\n", "b" * 40)
    assert out
    assert "same version" in out


def test_check_rejects_an_older_or_unreadable_kit():
    with pytest.raises(ValueError, match="older"):
        bkc.compare(_REC, _CSS.format(v="0.4.9"), "b" * 40)
    with pytest.raises(ValueError, match="kit version"):
        bkc.compare(_REC, ":root {}", "b" * 40)


def test_main_exit_codes_and_report(tmp_path: Path):
    rec = tmp_path / "kit.json"
    rec.write_text(json.dumps(_REC))
    css = tmp_path / "kit.css"
    rep = tmp_path / "report.md"

    def run(text: str) -> int:
        css.write_text(text)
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
    assert rep.read_text().strip()
    assert run(_CSS.format(v="0.4.0")) == 2
    assert run("") == 2
