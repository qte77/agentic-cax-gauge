"""`caxgauge check` — the documented command M3 adopts against (plan §7.1 wave 4, §7.3)."""

import json
from pathlib import Path

import pytest
import trimesh

from caxgauge import cli
from caxgauge.report import build_report, write_report
from caxgauge.verify.preflight import preflight
from caxgauge.verify.substrate import POLYFETCH_ENV
from caxgauge.verify.types import BrowserResult, RenderedView, RenderResult, Status

FIXTURES = Path(__file__).parent / "fixtures"
GOOD = FIXTURES / "good.stl"  # 20 x 15 x 10 box, volume 3000


@pytest.fixture(autouse=True)
def _no_polyfetch(monkeypatch: pytest.MonkeyPatch) -> None:
    """Stub mode (plan §7.3 #8): no browser in unit tests, so browser + render SKIP."""
    monkeypatch.delenv(POLYFETCH_ENV, raising=False)


@pytest.fixture
def rendered(monkeypatch: pytest.MonkeyPatch) -> list[str | None]:
    """Stand in for a working browser + render; returns the `section` of each render call."""
    sections: list[str | None] = []

    def render(mesh: Path, out: Path, *, section: str | None = None) -> RenderResult:
        sections.append(section)
        names = ("iso",) if section is None else ("iso", f"section-{section}")
        views = tuple(RenderedView(name=n, path=out / f"{mesh.stem}-{n}.png") for n in names)
        return RenderResult(
            status=Status.PASS,
            detail=f"{len(views)} view(s)",
            requested_views=names,
            views=views,
        )

    monkeypatch.setattr(cli, "render_views", render)
    monkeypatch.setattr(
        cli, "browser_load_check", lambda _mesh: BrowserResult(status=Status.PASS, detail="ok")
    )
    return sections


def _report(out: Path) -> dict[str, object]:
    return json.loads((out / "report.json").read_text())


@pytest.mark.usefixtures("rendered")
def test_bounded_good_part_is_review_exit_0(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    code = cli.main(
        ["check", str(GOOD), "--envelope", "21,16,11", "--volume-band", "2990,3010",
         "--out", str(tmp_path)]
    )  # fmt: skip
    assert code == 0
    assert _report(tmp_path)["verdict"] == "review"
    out = capsys.readouterr().out
    assert "review" in out
    assert "necessary, not sufficient" in out.lower()
    assert "verified" not in out.lower()


def test_headline_silent_fusion_loss_fails_through_the_cli(tmp_path: Path):
    intended = trimesh.load(FIXTURES / "feature_absorbed_intended.stl", file_type="stl")
    assert isinstance(intended, trimesh.Trimesh)
    low, high = intended.volume * 0.99, intended.volume * 1.01
    code = cli.main(
        ["check", str(FIXTURES / "feature_absorbed_buggy.stl"),
         "--volume-band", f"{low},{high}", "--out", str(tmp_path)]
    )  # fmt: skip
    assert code == 1
    report = _report(tmp_path)
    assert report["verdict"] == "fail"
    volume = next(c for c in report["checks"] if c["name"] == "volume")  # type: ignore[union-attr]
    assert volume["status"] == "fail"


@pytest.mark.usefixtures("rendered")
def test_unbounded_run_names_the_absent_bounds_and_is_not_green(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    code = cli.main(["check", str(GOOD), "--out", str(tmp_path)])
    assert code == 0
    assert {"bbox", "volume"} <= set(_report(tmp_path)["skipped"])  # type: ignore[arg-type]
    out = capsys.readouterr().out
    assert "--envelope" in out
    assert "--volume-band" in out


def test_no_render_skips_the_browser_legs_without_running_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    def boom(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("must not run with --no-render")

    monkeypatch.setattr(cli, "render_views", boom)
    monkeypatch.setattr(cli, "browser_load_check", boom)
    assert cli.main(["check", str(GOOD), "--no-render", "--out", str(tmp_path)]) == 3
    assert _report(tmp_path)["verdict"] == "preflight-only"
    checks = {c["name"]: c for c in _report(tmp_path)["checks"]}  # type: ignore[union-attr]
    assert checks["render"]["status"] == "skip"
    assert "--no-render" in checks["render"]["detail"]


def test_without_polyfetch_the_run_is_preflight_only_exit_3(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    # Not `review`/0: nothing was rendered, so there is nothing for a human to decide on.
    assert cli.main(["check", str(GOOD), "--out", str(tmp_path)]) == 3
    assert _report(tmp_path)["verdict"] == "preflight-only"
    assert "verdict: preflight-only" in capsys.readouterr().out
    assert "No render" in (tmp_path / "report.html").read_text()


@pytest.mark.usefixtures("rendered")
def test_source_option_puts_the_design_script_in_the_report(tmp_path: Path):
    source = tmp_path / "part.py"
    source.write_text("Box(20, 15, 10)\n")
    out = tmp_path / "report"
    assert cli.main(["check", str(GOOD), "--source", str(source), "--out", str(out)]) == 0
    assert _report(out)["source"] == source.as_posix()
    assert "Box(20, 15, 10)" in (out / "report.html").read_text()


@pytest.mark.parametrize(
    "args",
    [
        ["check", str(GOOD), "--source", "does-not-exist.py"],
        ["check", str(GOOD), "--envelope", "1,2"],
        ["check", str(GOOD), "--envelope", "a,b,c"],
        ["check", str(GOOD), "--volume-band", "10,1"],
        ["check", "does-not-exist.stl"],
        ["check", str(GOOD), "--intent", "does-not-exist.json"],
        ["check", str(GOOD), "--intent", str(GOOD)],
        ["check", str(GOOD), "--section", "w"],
        ["check", str(GOOD), "--section", "Z@5"],
        ["check", str(GOOD), "--section", "z@"],
        ["check", str(GOOD), "--section", "z@nan"],
        ["check", str(GOOD), "--section", "z@1_0"],
        [],
    ],
)
def test_usage_errors_exit_2(args: list[str], tmp_path: Path):
    with pytest.raises(SystemExit) as exc:
        cli.main([*args, "--out", str(tmp_path)] if args else args)
    assert exc.value.code == 2


def test_orbit_switch_copies_the_viewer_beside_the_report_and_default_does_not(tmp_path: Path):
    plain, orbit = tmp_path / "plain", tmp_path / "orbit"
    assert cli.main(["check", str(GOOD), "--no-render", "--out", str(plain)]) == 3
    assert cli.main(["check", str(GOOD), "--no-render", "--orbit", "--out", str(orbit)]) == 3
    assert not (plain / "viewer").exists()
    assert not (plain / "mesh.stl").exists()
    assert (orbit / "viewer" / "index.html").is_file()
    assert (orbit / "mesh.stl").read_bytes() == GOOD.read_bytes()
    assert _report(plain) == _report(orbit)
    assert "<iframe" in (orbit / "report.html").read_text()


def _intent_file(tmp_path: Path) -> Path:
    path = tmp_path / "intent.json"
    path.write_text('{"features": [{"name": "Lid seat", "where": "top face"}]}')
    return path


@pytest.mark.usefixtures("rendered")
def test_intent_option_puts_the_claimed_features_in_the_report(tmp_path: Path):
    out = tmp_path / "report"
    intent = _intent_file(tmp_path)
    assert cli.main(["check", str(GOOD), "--intent", str(intent), "--out", str(out)]) == 0
    assert _report(out)["intent"] == {"features": [{"name": "Lid seat", "where": "top face"}]}
    html = (out / "report.html").read_text()
    assert "Claimed by the design, not checked" in html
    assert "Lid seat" in html


def test_a_malformed_intent_file_is_a_usage_error_that_names_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    path = tmp_path / "typo.json"
    path.write_text('{"featurs": []}')
    with pytest.raises(SystemExit) as exc:
        cli.main(["check", str(GOOD), "--intent", str(path), "--out", str(tmp_path / "out")])
    assert exc.value.code == 2
    err = capsys.readouterr().err
    assert "typo.json" in err
    assert "featurs" in err
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize("section", ["x", "y@-2.5", "z@5", "z@+.5e1"])
def test_section_option_reaches_the_render_and_the_report(
    tmp_path: Path, rendered: list[str | None], section: str
):
    assert cli.main(["check", str(GOOD), "--section", section, "--out", str(tmp_path)]) == 0
    assert rendered == [section]
    html = (tmp_path / "report.html").read_text()
    assert f"<figcaption>section-{section}</figcaption>" in html


def test_without_the_view_switches_the_report_is_unchanged(
    tmp_path: Path, rendered: list[str | None]
):
    plain, expected = tmp_path / "cli", tmp_path / "expected"
    assert cli.main(["check", str(GOOD), "--out", str(plain)]) == 0
    assert rendered == [None]
    # The same run built without either keyword, as before the switches existed.
    report = build_report(
        GOOD,
        preflight(GOOD),
        cli.browser_load_check(GOOD),
        cli.render_views(GOOD, expected),
    )
    write_report(report, expected)
    for name in ("report.json", "report.html"):
        assert (plain / name).read_text() == (expected / name).read_text()


def test_section_with_no_render_adds_no_png(tmp_path: Path):
    args = ["check", str(GOOD), "--no-render", "--section", "z@5", "--out", str(tmp_path)]
    assert cli.main(args) == 3
    assert _report(tmp_path)["views"] == []
    assert not list(tmp_path.glob("*.png"))


@pytest.mark.parametrize("switch", ["--intent", "--section"])
def test_view_switch_help_says_it_is_not_a_check(switch: str, capsys: pytest.CaptureFixture[str]):
    with pytest.raises(SystemExit):
        cli.main(["check", "--help"])
    text = " ".join(capsys.readouterr().out.split())
    wording = {
        "--intent": "Claimed features, listed beside the renders (not checked)",
        "--section": "Also render a cut through the part (not a check)",
    }[switch]
    assert wording in text
