"""Read a nasa/T2S bracket case and report the rows plan 010 can check (plan 010, row A).

Usage: uv run python -I bench/t2s_checks.py problem.json

The case is a T2S `problem.json` in the challenge's structures format. The reader checks the
fields this module uses, with strict types (a number given as text is refused). It refuses a
`schema_version` it does not know, and a missing one, because the rules change between
versions. It also refuses an unknown key inside the blocks T2S itself closes (points, vectors,
bolt specs, design constraints, materials), so a misspelled limit there never turns into a
quiet skip. Top-level and geometry keys it does not read are ignored, as T2S leaves them open.

Row A measures nothing: every row reports `skip` with its reason, and the verdict is `review`.
A report is never green: strength and first mode need FEA, which this gauge does not do, so the
best verdict is `review`, and a human decides from the render. Exit 0 when no row failed, 1 when
one did, 2 when the case cannot be read, so nothing was checked.

Sizes are read as names (`M4`, `#6`, `1/4`), not diameters; no size table is applied yet.
"""

from __future__ import annotations

import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Annotated, Literal, cast

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

PASS = "pass"  # noqa: S105 — a check outcome, not a credential
FAIL = "fail"
SKIP = "skip"

KNOWN_VERSIONS = frozenset({"0.57"})

REPORT_NOTE = (
    "These checks cover part of T2S's must-haves; passing them does not mean the design passes "
    "the challenge."
)

ROWS = (
    "validity",
    "one body",
    "units",
    "frame",
    "M1 strength",
    "M2 first mode",
    "M3 mass",
    "M4 keep-outs",
    "M4 behind a slab",
    "M5 fastener holes",
    "hole size",
    "M6 material",
    "M7 manufacturable",
    "M8 hole depth",
    "M8 seat",
    "M8 tool access",
)

_ROW_B = "not built yet (plan 010 row B)"
_ROW_C = "not built yet (plan 010 row C)"
_FEA = "needs FEA, not done here"


class CaseError(ValueError):
    """The case cannot be read, so nothing was checked."""


Finite = Annotated[float, Field(allow_inf_nan=False)]
Positive = Annotated[float, Field(gt=0, allow_inf_nan=False)]


class _Closed(BaseModel):
    """A block T2S closes: an unknown key is refused."""

    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class _Open(BaseModel):
    """A block T2S leaves open: keys this module does not read are ignored."""

    model_config = ConfigDict(extra="ignore", frozen=True, strict=True)


class Point3D(_Closed):
    """A location in millimetres, in the case's frame."""

    x: Finite
    y: Finite
    z: Finite


class Vector3D(Point3D):
    """A direction; a zero vector cannot give an axis."""

    @model_validator(mode="after")
    def _not_zero(self) -> Vector3D:
        if self.x == 0 and self.y == 0 and self.z == 0:
            raise ValueError("install_vector is zero")
        return self


class BoltSpec(_Closed):
    """A fastener size by name; `thread_pitch` is TPI for inch sizes, mm for metric."""

    size: Annotated[str, Field(min_length=1)]
    thread_pitch: Finite | None = None


class Fastener(_Open):
    """A fixed or load fastener."""

    name: str
    type: Literal["bolt", "insert", "screw"] | None = None
    location: Point3D = Field(alias="location (mm)")
    install_vector: Vector3D
    mount_type: Literal["clearance", "threaded"]
    bolt_spec: BoltSpec


class LoadInterface(_Open):
    """A carried point mass and the fasteners that hold it."""

    load_name: str
    load_fasteners: Annotated[list[Fastener], Field(min_length=1)]


class StepObstacle(_Open):
    """A keep-out volume from a STEP file supplied with the case, already in the case frame."""

    type: Literal["step"]
    # A bare .step or .stp file name, as the T2S schema requires: no directory part.
    file: Annotated[str, Field(pattern=r"^[^/\\]+\.([Ss][Tt][Ee][Pp]|[Ss][Tt][Pp])$")]


class BoxObstacle(_Open):
    """A box keep-out volume, rotated by `rx`, `ry`, `rz` degrees."""

    type: Literal["box"]
    center: Point3D = Field(alias="center (mm)")
    length: Positive = Field(alias="length (mm)")
    width: Positive = Field(alias="width (mm)")
    height: Positive = Field(alias="height (mm)")
    rx: Finite = 0.0
    ry: Finite = 0.0
    rz: Finite = 0.0


class ConePoint(_Closed):
    """One end of a cone or cylinder."""

    location: Point3D = Field(alias="location (mm)")
    radius: Annotated[float, Field(ge=0, allow_inf_nan=False)] = Field(alias="radius (mm)")


class ConeObstacle(_Open):
    """A cone keep-out volume (a cylinder when both radii are equal)."""

    type: Literal["cone"]
    start: ConePoint
    end: ConePoint


Obstacle = Annotated[StepObstacle | BoxObstacle | ConeObstacle, Field(discriminator="type")]


class Geometry(_Open):
    """All geometry, in one frame, in millimetres."""

    fixed_fasteners: Annotated[list[Fastener], Field(min_length=1)]
    loading_interfaces: Annotated[list[LoadInterface], Field(min_length=1)]
    obstacles: list[Obstacle] = []


class NamedMaterial(_Closed):
    """A material by name only: no density to weigh the part with."""

    name: str
    property_reference: str | None = None


class CustomMaterial(_Closed):
    """A material with its properties."""

    name: str | None = None
    property_reference: str | None = None
    modulus: Positive = Field(alias="modulus_of_elasticity (MPa)")
    poisson_ratio: Finite
    density: Positive = Field(alias="density (kg/m^3)")
    yield_strength: Positive = Field(alias="yield_strength (MPa)")
    cte: Finite | None = Field(default=None, alias="cte (1/K)")
    reference_temperature: Finite | None = Field(default=None, alias="reference_temperature (K)")
    thermal_conductivity: Finite | None = Field(default=None, alias="thermal_conductivity (W/m-K)")


class DesignConstraints(_Closed):
    """The case's limits; each is optional."""

    safety_factor: Positive | None = None
    min_natural_frequency: Positive | None = Field(default=None, alias="min_natural_frequency (Hz)")
    max_mass: Positive | None = Field(default=None, alias="max_mass (kg)")
    manufacturing_method: str | None = None


class _Problem(_Open):
    schema_version: str
    bracket_id: str
    geometry: Geometry
    material: CustomMaterial | NamedMaterial | str
    design_constraints: DesignConstraints = DesignConstraints()
    optimization_criteria: Literal["minimize_mass", "maximize_stiffness"] = "minimize_mass"

    @model_validator(mode="after")
    def _stiffness_needs_a_mass_cap(self) -> _Problem:
        if (
            self.optimization_criteria == "maximize_stiffness"
            and self.design_constraints.max_mass is None
        ):
            raise ValueError("maximize_stiffness needs design_constraints max_mass (kg)")
        return self


@dataclass(frozen=True)
class Case:
    """What the checks use from a case."""

    bracket_id: str
    schema_version: str
    fasteners: tuple[Fastener, ...]
    obstacles: tuple[StepObstacle | BoxObstacle | ConeObstacle, ...]
    obstacle_types: tuple[str, ...]
    density_kg_m3: float | None
    max_mass_kg: float | None
    min_frequency_hz: float | None


@dataclass(frozen=True)
class Result:
    """One row's outcome; `detail` says what was measured, or why nothing was."""

    name: str
    status: str
    detail: str


@dataclass(frozen=True)
class Report:
    """Every row for one case; `verdict` is `fail` or `review`, never green."""

    case: str
    schema_version: str
    verdict: str
    note: str
    results: tuple[Result, ...]


def load_case(raw: object) -> Case:
    """Read a parsed `problem.json`; raise `CaseError` when it cannot be used."""
    if not isinstance(raw, dict):
        raise CaseError("the case is not a JSON object")
    version = cast("dict[str, object]", raw).get("schema_version")
    if not isinstance(version, str) or version not in KNOWN_VERSIONS:
        known = ", ".join(sorted(KNOWN_VERSIONS))
        raise CaseError(f"schema_version {version!r} is not one this reader knows ({known})")
    try:
        p = _Problem.model_validate(raw)
    except ValidationError as err:
        raise CaseError(str(err)) from err
    fasteners = [*p.geometry.fixed_fasteners]
    for li in p.geometry.loading_interfaces:
        fasteners.extend(li.load_fasteners)
    dc = p.design_constraints
    return Case(
        bracket_id=p.bracket_id,
        schema_version=p.schema_version,
        fasteners=tuple(fasteners),
        obstacles=tuple(p.geometry.obstacles),
        obstacle_types=tuple(o.type for o in p.geometry.obstacles),
        density_kg_m3=p.material.density if isinstance(p.material, CustomMaterial) else None,
        max_mass_kg=dc.max_mass,
        min_frequency_hz=dc.min_natural_frequency,
    )


def _mass_reason(case: Case) -> str:
    if case.max_mass_kg is None:
        return "no mass limit in case"
    if case.density_kg_m3 is None:
        return "no density in case"
    return _ROW_B


def report(case: Case) -> Report:
    """Every plan 010 row for this case; the verdict is `fail` or `review`, never green."""
    reasons = {
        "validity": _ROW_B,
        "one body": _ROW_B,
        "units": _ROW_B,
        "frame": _ROW_B,
        "M1 strength": _FEA,
        "M2 first mode": _FEA if case.min_frequency_hz is not None else f"{_FEA}; no floor in case",
        "M3 mass": _mass_reason(case),
        "M4 keep-outs": _ROW_C,
        "M4 behind a slab": "slabs not marked in the case files",
        "M5 fastener holes": _ROW_C,
        "hole size": f"{_ROW_C}; no size source",
        "M6 material": "judgement, left to the T2S maintainer",
        "M7 manufacturable": "judgement, left to the T2S maintainer",
        "M8 hole depth": f"{_ROW_B}; hole depth, not full thread",
        "M8 seat": "flat seat not checked",
        "M8 tool access": "no tool size given",
    }
    results = tuple(Result(name, SKIP, reasons[name]) for name in ROWS)
    failed = any(r.status == FAIL for r in results)
    return Report(
        case=case.bracket_id,
        schema_version=case.schema_version,
        verdict="fail" if failed else "review",
        note=REPORT_NOTE,
        results=results,
    )


def main(argv: list[str]) -> int:
    """Print the report as JSON; exit 0, 1 on a failed row, 2 when the case cannot be read."""
    if len(argv) != 2:
        print("usage: t2s_checks.py problem.json", file=sys.stderr)
        return 2
    try:
        case = load_case(json.loads(Path(argv[1]).read_text(encoding="utf-8")))
    # ValueError covers bad JSON, a file that is not UTF-8 and CaseError; RecursionError covers
    # JSON nested too deep to parse. Each means nothing was checked, so exit 2, never 1.
    except (OSError, ValueError, RecursionError) as err:
        print(f"t2s_checks: cannot read the case: {err}", file=sys.stderr)
        return 2
    out = report(case)
    print(json.dumps(asdict(out), indent=2))
    return 1 if out.verdict == FAIL else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
