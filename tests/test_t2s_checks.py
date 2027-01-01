"""The nasa/T2S case reader and checks report (plan 010, row A).

`bench/t2s_checks.py` reads a T2S `problem.json` and reports every plan 010 row. In row A
nothing is measured yet, so every row reports `skip` with its reason. The case below is
hand-written to the shape of the structures format (schema 0.57) with our own names and
numbers: no T2S file is copied or committed.
"""

import copy
import json
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

import pytest

# isort: split
from t2s_checks import (
    FAIL,
    KNOWN_VERSIONS,
    REPORT_NOTE,
    ROWS,
    SKIP,
    CaseError,
    load_case,
    report,
)

SCRIPT = Path(__file__).resolve().parent.parent / "bench" / "t2s_checks.py"


def _fastener(name: str, x: float, mount: str, size: str = "M5") -> dict[str, Any]:
    return {
        "type": "bolt",
        "name": name,
        "location (mm)": {"x": x, "y": 10.0, "z": 0.0},
        "install_vector": {"x": 0, "y": 0, "z": -1},
        "mount_type": mount,
        "bolt_spec": {"size": size, "thread_pitch": 0.8},
    }


CASE: dict[str, Any] = {
    "schema_version": "0.57",
    "bracket_id": "T01",
    "project_name": "",
    "project_desc": "",
    "geometry": {
        "fixed_fasteners": [_fastener("F1", 0.0, "clearance"), _fastener("F2", 40.0, "clearance")],
        "loading_interfaces": [
            {
                "load_name": "Box",
                "load_location (mm)": {"x": 20.0, "y": 30.0, "z": 25.0},
                "load_mass (kg)": 1.5,
                # T2S load fasteners usually omit `type`; the reader must accept that.
                "load_fasteners": [
                    {k: v for k, v in _fastener("L1", 20.0, "threaded").items() if k != "type"}
                ],
            }
        ],
        "obstacles": [{"type": "step", "file": "obstacles.step"}],
    },
    "material": {
        "name": "Test alloy",
        "property_reference": "made up for a test",
        "modulus_of_elasticity (MPa)": 70000,
        "poisson_ratio": 0.33,
        "density (kg/m^3)": 2800,
        "yield_strength (MPa)": 250,
    },
    "load_factors (g)": {"x": 3.0, "y": 3.0, "z": 3.0},
    "design_constraints": {
        "safety_factor": 1.5,
        "min_natural_frequency (Hz)": 120,
        "manufacturing_method": "any",
    },
    "optimization_criteria": "minimize_mass",
    "additional_notes": [],
}


def _case(**changes: object) -> dict[str, Any]:
    case = copy.deepcopy(CASE)
    case.update(changes)
    return case


def _by_name(case: dict[str, Any]) -> dict[str, Any]:
    return {r.name: r for r in report(load_case(case)).results}


# --- the reader -----------------------------------------------------------------------------


def test_a_valid_case_loads() -> None:
    case = load_case(CASE)
    assert case.bracket_id == "T01"
    assert [f.name for f in case.fasteners] == ["F1", "F2", "L1"]
    assert case.max_mass_kg is None
    assert case.density_kg_m3 == 2800


def test_only_known_schema_versions_load() -> None:
    assert "0.57" in KNOWN_VERSIONS
    with pytest.raises(CaseError, match="schema_version"):
        load_case(_case(schema_version="0.58"))


def test_a_missing_schema_version_is_refused() -> None:
    # Optional upstream, but the rules change between versions, so this reader needs it.
    case = _case()
    del case["schema_version"]
    with pytest.raises(CaseError, match="schema_version"):
        load_case(case)


@pytest.mark.parametrize(
    "path",
    [
        ("bracket_id",),
        ("geometry", "fixed_fasteners"),
        ("geometry", "fixed_fasteners", 0, "location (mm)"),
        ("geometry", "fixed_fasteners", 0, "bolt_spec", "size"),
        ("geometry", "loading_interfaces", 0, "load_fasteners", 0, "mount_type"),
    ],
)
def test_a_missing_field_is_refused(path: tuple[Any, ...]) -> None:
    case = _case()
    node: Any = case
    for key in path[:-1]:
        node = node[key]
    del node[path[-1]]
    with pytest.raises(CaseError):
        load_case(case)


@pytest.mark.parametrize(
    "path",
    [
        ("design_constraints",),
        ("geometry", "fixed_fasteners", 0, "bolt_spec"),
        ("geometry", "fixed_fasteners", 0, "location (mm)"),
        ("geometry", "fixed_fasteners", 0, "install_vector"),
        ("material",),
    ],
)
def test_an_unknown_key_in_a_strict_block_is_refused(path: tuple[Any, ...]) -> None:
    # A misspelled limit or size must not be read as absent and turn into a quiet skip.
    case = _case()
    node: Any = case
    for key in path:
        node = node[key]
    node["max_mass_kg"] = 1.0
    with pytest.raises(CaseError):
        load_case(case)


@pytest.mark.parametrize(
    ("path", "value"),
    [
        (("geometry", "fixed_fasteners"), []),
        (("geometry", "fixed_fasteners", 0, "mount_type"), "glued"),
        (("geometry", "fixed_fasteners", 0, "install_vector"), {"x": 0, "y": 0, "z": 0}),
        (("geometry", "fixed_fasteners", 0, "location (mm)", "x"), float("nan")),
        (("geometry", "obstacles", 0, "type"), "sphere"),
        (("design_constraints", "max_mass (kg)"), 0),
        (("material", "density (kg/m^3)"), -1),
    ],
)
def test_a_bad_value_is_refused(path: tuple[Any, ...], value: object) -> None:
    case = _case()
    node: Any = case
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value
    with pytest.raises(CaseError):
        load_case(case)


def test_a_named_material_loads_without_a_density() -> None:
    assert load_case(_case(material={"name": "Some alloy"})).density_kg_m3 is None
    assert load_case(_case(material="Some alloy")).density_kg_m3 is None


def test_box_and_cone_obstacles_are_kept_not_dropped() -> None:
    case = _case()
    case["geometry"]["obstacles"] = [
        {"type": "box", "center (mm)": {"x": 0, "y": 0, "z": 0}},
        {"type": "cone"},
        {"type": "step", "file": "obstacles.step"},
    ]
    assert load_case(case).obstacle_types == ("box", "cone", "step")


# --- the report -----------------------------------------------------------------------------


def test_the_report_lists_every_row_in_order() -> None:
    out = report(load_case(CASE))
    assert [r.name for r in out.results] == list(ROWS)
    assert len(set(ROWS)) == len(ROWS)


def test_in_row_a_every_row_skips_with_a_reason() -> None:
    for r in report(load_case(CASE)).results:
        assert r.status == SKIP, r
        assert r.detail.strip(), r


def test_an_all_skip_report_reads_review_never_green() -> None:
    out = report(load_case(CASE))
    assert out.verdict == "review"
    assert out.note == REPORT_NOTE
    assert "not mean the design passes" in REPORT_NOTE


def test_fea_rows_say_why() -> None:
    rows = _by_name(CASE)
    assert "FEA" in rows["M1 strength"].detail
    assert "FEA" in rows["M2 first mode"].detail
    no_floor = _case()
    del no_floor["design_constraints"]["min_natural_frequency (Hz)"]
    assert "no floor in case" in _by_name(no_floor)["M2 first mode"].detail


def test_mass_skip_names_what_is_missing() -> None:
    assert "no mass limit in case" in _by_name(CASE)["M3 mass"].detail
    limited = _case()
    limited["design_constraints"]["max_mass (kg)"] = 0.2
    assert "no mass limit" not in _by_name(limited)["M3 mass"].detail
    named = _case(material={"name": "Some alloy"})
    named["design_constraints"]["max_mass (kg)"] = 0.2
    assert "no density in case" in _by_name(named)["M3 mass"].detail


def test_the_hole_depth_row_says_it_is_not_full_thread() -> None:
    assert "not full thread" in _by_name(CASE)["M8 hole depth"].detail


def test_the_report_never_says_verified() -> None:
    text = json.dumps(asdict(report(load_case(CASE)))).lower()
    assert "verified" not in text


# --- the command line -----------------------------------------------------------------------


def _run(tmp_path: Path, case: object) -> subprocess.CompletedProcess[str]:
    path = tmp_path / "problem.json"
    path.write_text(case if isinstance(case, str) else json.dumps(case), encoding="utf-8")
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), str(path)],
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_prints_the_report_and_exits_0_with_no_fail(tmp_path: Path) -> None:
    done = _run(tmp_path, CASE)
    assert done.returncode == 0, done.stderr
    out = json.loads(done.stdout)
    assert out["verdict"] == "review"
    assert [r["name"] for r in out["results"]] == list(ROWS)
    assert all(r["status"] == SKIP for r in out["results"])
    assert FAIL not in {r["status"] for r in out["results"]}


@pytest.mark.parametrize("case", ["{not json", _case(schema_version="9.9")])
def test_cli_exits_2_when_the_case_cannot_be_read(tmp_path: Path, case: object) -> None:
    done = _run(tmp_path, case)
    assert done.returncode == 2
    assert done.stdout == ""
    assert done.stderr.strip()
