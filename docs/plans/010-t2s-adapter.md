---
title: Plan 010 — a T2S adapter, from NASA's bracket case files to gauge checks
purpose: Decide whether and how the gauge reads a nasa/T2S case and a candidate bracket, runs the deterministic checks the case files allow, and renders the part with its keep-outs for a human
created: 2026-12-31
updated: 2026-12-31
status: proposed — plan only, no code; building waits for the owner's approval of this plan (gate G0)
---

# Plan 010: a T2S adapter

Plan of record: [001](001-v0.md). Landscape entry: nasa/T2S in
[landscape decisions §3.2](../landscape-decisions.md#32-adjacent-projects). This plan proposes
new scope while the project is paused on #97. Nothing here starts until the owner approves it
(G0). The verification-honesty rule holds throughout: a passing check is necessary, not
sufficient; an unsupplied bound reports `SKIP`; the word "verified" does not appear in a report.

## Handoff: read this first

**Owner decision, 2026-12-31 (verbatim):** T2S = "Landscape entry only (Recommended), Draft
Question issues, Plan a T2S adapter"; gates = "Stay paused (Recommended)". So this file is a
plan, not a go-ahead to build.

**State on 2026-12-31:** `main` is `0002aea`, with the T2S landscape entry merged (#247). Two draft
questions for the T2S maintainer (how mounting slabs are marked, what tool space M8 assumes)
are with the owner and not posted. The CAD extra (`build123d`) is not installed in the dev
environment, and the dev disk has under 2 GB free, so any build needs the owner's disk decision
first (G1).

## 1. What T2S gives, and what the gauge can honestly say about it

The challenge (nasa/T2S, read at v0.57, commit `ada84a9`) gives 18 spacecraft bracket cases.
Each case has a `problem.json` in the challenge's own structures format (fixed and load
fasteners with location, install direction, mount type and size; carried point masses; load
factors; a custom material; limits; the objective) and an `obstacles.step` of keep-out solids
in millimetres, in the same frame. A candidate is a STEP file.

Per must-have, what this gauge could report. The case files give sizes as names (`#0` to `#12`,
`1/4`, `3/8`, `M4`, `M8`), not diameters, and holes are plain cylinders with no modelled thread
(T2S challenge README, conventions). Only 2 of the 18 cases set a mass limit.

| T2S rule | What the gauge would report | Why |
|---|---|---|
| M1 strength | `SKIP`: "needs FEA, not done here" | Plan 001 §2 keeps CAE "documented only, not built" |
| M2 first-mode floor | `SKIP`, same reason; `SKIP` "no floor in case" when the case has none | As M1 |
| M3 mass | `PASS`/`FAIL` against `max_mass (kg)`: volume (mm³ → m³) × `density (kg/m^3)`, all bracket material counted; `SKIP` when the case sets no limit (16 of 18) | Deterministic. One-sided, so an empty part passes: like M4, it reports `SKIP` "not meaningful without M5" unless M5 passes |
| M4 keep-outs (solids) | `PASS`/`FAIL` on the overlap volume between candidate and obstacle solids, under a stated tolerance (Q5) | One-sided: `SKIP` "not meaningful without M5" unless M5 passes (the same pairing as BENCH-MEP's no-clash rule, plan 001 §5) |
| M4 behind a slab | `SKIP`: "slabs not marked in the case files" | The STEP bodies carry generic names and the JSON doesn't list slabs; unblocked if the maintainer answers draft question 1 |
| M5 fasteners connected | `PASS`/`FAIL` per fastener: a cylindrical hole face coaxial with the fastener axis, on the bracket side `mount_type` sets, with its diameter inside a two-sided window (Q5); plus one connected solid | Deterministic, but a proxy for "connected"; Q2 |
| M6 material | `SKIP`: "judgement" | Alloy substitution is the maintainer's call |
| M7 manufacturable | `SKIP`: "judgement" | Same |
| M8 hole depth (threaded) | `PASS`/`FAIL`: length of the coaxial hole wall from where the fastener enters ≥ 1.5 D, D from a cited size table; unknown size → `SKIP`. Labelled "hole depth, not full thread" | A proxy: T2S asks for 1.5 D of full thread, but threads are not modelled |
| M8 seat (clearance) | `SKIP`: "flat seat not checked" | Not in scope for a first build |
| M8 tool access | `SKIP`: "no tool size given" | Unblocked if the maintainer answers draft question 2 |
| Render | Four views and the orbit, keep-out solids drawn translucent, fastener axes drawn | The render is the gate; a human decides (plan 001 §3) |

**Validity first.** Two more checks run before the table: **solid validity** and **one body**.
If either fails, M3, M4, M5 and M8 report `SKIP` "invalid solid": a mass or overlap measured on a
broken solid means nothing. **The maintainer screens the same way.** On a 2026-12-31 entry
([nasa/T2S#7][t2s-7], a pull request) the maintainer reported geometry checks before any
analysis: mass, a single body, nothing in the keep-outs, every hole found at an accepted size.
The entry then stopped on a faulty solid in the STEP and on walls too thin for their mesh to run.

**Status, not green.** A run with M1 and M2 always `SKIP` is never green under this gauge's rule
(a `SKIP` is never green); the best verdict a T2S run can reach is `review`. The report states,
near its verdict: *these checks cover part of T2S's must-haves; passing them does not mean the
design passes the challenge.* The leaderboard's word for its own re-run is not echoed.

**Units and frame are assumed, then checked.** T2S fixes millimetres and one frame for the case.
The candidate's STEP unit is read, not assumed; a candidate whose bounding box sits nowhere near
the fasteners fails a frame check before the rest runs.

## 2. Shape

Proposed default (Q6): **a `bench/` pair, like BENCH-MEP**, not a package subcommand.

- **`bench/t2s_facts.py` measures** with build123d (volume, bodies, validity, overlap volume,
  coaxial hole faces and their depths). It is a local tool, like `bench/ifc_facts.py`, so it
  adds no package dependency and leaves plan 001 §2's STL input contract unchanged.
- **`bench/t2s_checks.py` decides** in pure Python from the facts and the case: every `PASS`,
  `FAIL` and `SKIP` above. CI tests it with hand-written facts, including a known-bad case per
  check and an empty part.
- **The render** reuses `caxgauge check` on the candidate tessellated to STL, with the keep-outs
  added as an overlay (row E). Preflight results on that STL test our own export, not the
  candidate, and are labelled so.
- **The case reader is strict on what it uses** (pydantic) and refuses a `schema_version` it
  doesn't know: the rules went from v0.52 to v0.57 between 2026-12-29 and 12-31. T2S itself is
  strict only in value objects and `design_constraints`; ours is strict on the fields it reads.
- **No T2S files are committed.** Tests use fixtures we write ourselves. Fixtures built with
  build123d are not independent of build123d measurements, so the decision layer is tested on
  hand-written facts.

The alternative, a `caxgauge t2s` subcommand behind the `cad` extra, would widen plan 001 §2's
input contract to STEP (Q1b) and needs a `make test_cad` that CI doesn't run.

## 3. Rows

Each row is one topic PR, TDD first (the failing test, then the code), reviewed by one fresh
reviewer, merged on green CI. CI deselects `cad` tests, so rows that measure (B, C) are tested
in CI only through the decision layer; their measuring tests are marked and run locally.

| Row | What | Done when |
|---|---|---|
| **G0** | Owner approves this plan (or changes it), with answers to Q1–Q6 | Owner answers recorded here, verbatim |
| **G1** | Owner disk decision: where build123d installs (dev disk < 2 GB free) | Owner answer recorded; install location has ≥ 2 GB |
| **A** | Case reader, the report skeleton with every T2S row as `SKIP` and the report sentence | CI tests: a valid fixture loads; unknown version, missing field and unknown key in a strict block fail; the report lists every row; no "verified" |
| **B** | Validity, one body, frame check, M3 mass, M8 hole depth | CI tests on facts: known-good and known-bad per check; invalid solid → dependents `SKIP`; no limit → `SKIP`; unknown size → `SKIP`. Marked local test measures fixtures |
| **C** | M4 overlap and M5 hole faces, with M3/M4 reporting `SKIP` unless M5 passes | CI tests on facts: overlap over tolerance fails; touching passes; hole outside the window fails; an empty part fails M5 and leaves M3/M4 `SKIP` |
| **E** | Render overlay: keep-outs translucent, fastener axes | Marked browser test: the overlay shows in every view; a human looks at one real case's report |
| **F** | Docs: README, CONTRIBUTING, CHANGELOG, plan 001 row | Links and lint pass |

## 4. Open questions for the owner (asked at G0)

- **Q1. Build at all, and when?** After #97, or as an exception to the pause like BENCH-MEP?
- **Q1b. Input contract** (only if Q6 picks the subcommand). Plan 001 §2 locks the CAD input to
  an exported STL; a `caxgauge t2s` command taking STEP widens that, and plan 001 §2 would say so.
- **Q2. The M5 proxy.** A coaxial hole face on the right side, at an accepted size, stands in for
  "connected". Accept, or ask the maintainer how they judge M5 first?
- **Q3. Wait for the maintainer?** Post draft questions 1 and 2 first, so the slab and tool-space
  rows can be real checks instead of `SKIP`, or build with `SKIP` and revisit?
- **Q4. One real case in a marked test,** fetched at run time at the pinned commit (CC0), or
  synthetic fixtures only?
- **Q5. Tolerances and size source.** The overlap tolerance (proposed: 0.01 mm³ and no
  penetration deeper than 0.01 mm), the hole-diameter windows (T2S says close or normal fit for
  clearance, tap drill up to nominal for threaded, and names no standard) and the size table for
  D. Without a cited source, the check reports `SKIP`.
- **Q6. `bench/` pair or package subcommand?** Proposed: `bench/`, as above.

## 5. Risks

- **False confidence.** Passing rows look like "passes the challenge". Mitigation: the report
  sentence; M1 and M2 always `SKIP`, so a T2S run never reads green; M3 and M4 `SKIP` unless M5
  passes; dependents `SKIP` on an invalid solid.
- **Proxies.** M5 and M8 depth are stand-ins, labelled as such in the report.
- **Rule churn.** Pin the commit and `schema_version`; refuse unknown versions; one row to bump.
- **B-rep fragility.** OCP operations can fail on bad input; a failed measurement reports `FAIL`
  with the error, never `PASS`.
- **Scope creep.** No FEA, no generator, no submission tooling: those are out of scope for this gauge.

[t2s-7]: https://github.com/nasa/T2S/pull/7
