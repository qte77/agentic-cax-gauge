"""`caxgauge check MESH` — the documented command consumers adopt (plan §7.1 wave 4, §8).

Wiring only, no check logic. Writes `report.json` + `report.html` and exits `0` for
`review` (nothing obviously broken — a human decides), `1` for `fail`, `2` for a usage
error, `3` for `preflight-only` (nothing failed, but no render, so nothing to decide on).
There is no "pass" exit: green is necessary, not sufficient.
"""

import argparse
import re
import sys
from pathlib import Path

from caxgauge.intent import Intent, load_intent
from caxgauge.report import build_report, write_report
from caxgauge.verify.browser import browser_load_check
from caxgauge.verify.preflight import preflight
from caxgauge.verify.render import SECTION_AXES, render_views
from caxgauge.verify.types import NECESSARY_NOT_SUFFICIENT, BrowserResult, RenderResult, Status

_NO_RENDER = "skipped: --no-render given"
_EXIT = {"review": 0, "fail": 1, "preflight-only": 3}
# Reason: the viewer's `SECTION_PATTERN`; without a render nothing else reads the value.
_SECTION = re.compile(
    rf"[{''.join(SECTION_AXES)}](@[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?)?", re.ASCII
)


def _floats(text: str, count: int, name: str) -> tuple[float, ...]:
    parts = text.split(",")
    try:
        values = tuple(float(p) for p in parts)
    except ValueError:
        values = ()
    if len(values) != count:
        msg = f"{name} needs {count} comma-separated numbers, got {text!r}"
        raise argparse.ArgumentTypeError(msg)
    return values


def _envelope(text: str) -> tuple[float, float, float]:
    x, y, z = _floats(text, 3, "--envelope")
    return x, y, z


def _band(text: str) -> tuple[float, float]:
    low, high = _floats(text, 2, "--volume-band")
    if low > high:
        msg = f"--volume-band min {low} is greater than max {high}"
        raise argparse.ArgumentTypeError(msg)
    return low, high


def _existing_file(text: str) -> Path:
    path = Path(text)
    if not path.is_file():
        msg = f"file not found: {text}"
        raise argparse.ArgumentTypeError(msg)
    return path


def _intent(text: str) -> Intent:
    try:
        return load_intent(_existing_file(text))
    except ValueError as error:
        # argparse would replace a bare ValueError's message with its own.
        raise argparse.ArgumentTypeError(str(error)) from error


def _section(text: str) -> str:
    if not _SECTION.fullmatch(text):
        msg = f"--section needs x, y or z, optionally @<offset in mm>, got {text!r}"
        raise argparse.ArgumentTypeError(msg)
    return text


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="caxgauge", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check", help="Check one exported mesh and write a review report.")
    check.add_argument("mesh", type=_existing_file, help="Exported STL to check.")
    check.add_argument("--envelope", type=_envelope, metavar="X,Y,Z", help="Max extents (mm).")
    check.add_argument("--volume-band", type=_band, metavar="MIN,MAX", help="Volume (mm³).")
    check.add_argument(
        "--source",
        type=_existing_file,
        metavar="FILE",
        help="Design script shown beside the renders for comparison (not checked).",
    )
    check.add_argument(
        "--intent",
        type=_intent,
        metavar="FILE",
        help="Claimed features, listed beside the renders (not checked).",
    )
    check.add_argument(
        "--section",
        type=_section,
        metavar="AXIS[@OFFSET]",
        help="Also render a cut through the part (not a check).",
    )
    check.add_argument("--out", type=Path, help="Report directory (default: reports/<stem>).")
    check.add_argument(
        "--orbit",
        action="store_true",
        help="Embed an interactive orbit (copies the 2.1 MB viewer and the mesh into --out).",
    )
    check.add_argument("--no-render", action="store_true", help="Skip browser + render.")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run `caxgauge check`; return the exit status.

    Args:
        argv: Arguments without the program name (default: `sys.argv[1:]`).

    Returns:
        0 for `review`, 1 for `fail`, 3 for `preflight-only` (usage errors exit 2 via
        argparse).
    """
    args = _parser().parse_args(argv)
    mesh: Path = args.mesh
    out: Path = args.out or Path("reports") / mesh.stem

    checked = preflight(mesh, envelope=args.envelope, volume_band=args.volume_band)
    if args.no_render:
        browser = BrowserResult(status=Status.SKIP, detail=_NO_RENDER)
        render = RenderResult(status=Status.SKIP, detail=_NO_RENDER, requested_views=())
    else:
        browser = browser_load_check(mesh)
        render = render_views(mesh, out, section=args.section)

    report = build_report(mesh, checked, browser, render, source=args.source, intent=args.intent)
    _, html_path = write_report(report, out, orbit=args.orbit)

    print(f"verdict: {report.verdict}")
    print(NECESSARY_NOT_SUFFICIENT)
    for check in report.skipped:
        print(f"  SKIP {check.name}: {check.detail}")
    print(f"report: {html_path}")
    return _EXIT[report.verdict]


if __name__ == "__main__":
    sys.exit(main())
