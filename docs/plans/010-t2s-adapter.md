---
title: Plan 010 — a T2S adapter, from NASA's bracket case files to gauge checks
purpose: Decide whether and how the gauge reads a nasa/T2S case and a candidate bracket, runs the deterministic checks the case files allow, and renders the part with its keep-outs for a human
created: 2026-12-31
updated: 2027-01-01
status: proposed — G0 not given; the owner asked for a proposed approach to starting (2027-01-01, quoted in the Handoff); row A built in draft PR #250, not merged; Q1–Q3 and Q6 open (Q2 and Q3 falsified, back with the owner), Q4, Q5 and G1 answered
---

# Plan 010: a T2S adapter

Plan of record: [001](001-v0.md). Landscape entry: nasa/T2S in
[landscape decisions §3.2](../landscape-decisions.md#32-adjacent-projects). This plan proposes
new scope while the project is paused on #97. Nothing here merges until the owner approves it
(G0, not given). The verification-honesty rule holds throughout: a passing check is
necessary, not sufficient; an unsupplied bound reports `SKIP`; the word "verified" does not
appear in a report.

## Handoff: read this first

**Owner decision, 2026-12-31 (verbatim):** T2S = "Landscape entry only (Recommended), Draft
Question issues, Plan a T2S adapter"; gates = "Stay paused (Recommended)". So this file was a
plan, not a go-ahead to build.

**Owner decision, 2027-01-01 (verbatim):** asked "Plan 010 … needs your G0 to start. Start it?",
the owner answered "propose for 2 give go0 start"; #97 stays "Stay paused (Recommended)". We first
read that as G0 given and built row A. Asked again the same day, the owner answered: G0 reading
= "propose an approach for g0 start"; Q2–Q4 = "Let me pick each"; Q5 = "Keep, size SKIP
(Recommended)"; G1 = "/tmp, when row B starts (Recommended)". So **G0 is not given**: the owner
wants a proposed approach to starting first, and Q2, Q3 and Q4 asked one at a time. Row A stays
a draft PR (#250) until then. Q5: keep the tolerances proposed in §4, and hole size reports
`SKIP` until a size source is chosen. G1: build123d installs under `/tmp` when row B starts.

**Owner decision, 2027-01-01, third round (verbatim):** G0 approach = "discuss"; Q2 = "falsify ";
Q3 = "falsify"; Q4 = "Add one real case (Recommended)". So Q4 is answered: one real case goes
into a marked test, fetched at run time at the pinned commit. It is built only after G0. G0, Q2
and Q3 went back to the owner with the findings below; no answer yet.

**Falsification, 2027-01-01 (our reading of the public T2S record, not confirmed by the
maintainer):**

- Q2: nothing public shows how the maintainer finds a hole, and no published M5 verdict
  contradicts the proxy. But this plan contradicts itself. Q2 says "at an accepted size", while
  the M5 row in §1 leaves size to the hole-size row, which reports `SKIP` without a size source.
  The maintainer's pre-screen of [PR #7][t2s-7] counts holes at accepted sizes. So the M5 row as
  written is weaker than T2S's M5, and it gates M3 and M4. Row C also needs a concave-face test
  (a solid coaxial boss is not a hole). The owner picks the fix.
- Q3: the slab rule is partly published. The challenge README models an unknown mounting surface
  as a plain 10 mm slab behind the fasteners, and the structures format's `mount_type` sets which
  side is behind. One text-level geometry probe, not yet rerun, found the slabs in 3 of the 18
  cases (a favourable sample).
  Draft question 1's fallback rule is wrong for threaded fasteners: there "behind" points against
  the install direction (case A68). For M8, the published verifications say the maintainer judges
  installability, so an answer on tool space may still leave that row `SKIP`.

**State on 2027-01-01:** `main` is `03c69f2` (#247–#249 merged). Row A is built in draft PR #250:
`bench/t2s_checks.py` reads a case and reports every row as `SKIP`. It loads all 18 cases at the
pinned commit, checked locally without committing them. Two draft questions for the T2S
maintainer (how mounting slabs are marked, what tool space M8 assumes) are with the owner and
not posted. The CAD extra (`build123d`) is not installed in the dev environment; per G1 it
installs under `/tmp` when row B starts.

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
| M4 keep-outs (solids) | `PASS`/`FAIL` on penetration depth into the obstacle solids, under a stated tolerance (Q5); overlap volume reported, not judged | One-sided: `SKIP` "not meaningful without M5" unless M5 passes (the same pairing as BENCH-MEP's no-clash rule, plan 001 §5) |
| M4 behind a slab | `SKIP`: "slabs not marked in the case files" | The STEP bodies carry generic names and the JSON doesn't list slabs; unblocked if the maintainer answers draft question 1 |
| M5 fastener holes present | `PASS`/`FAIL` per fastener: a cylindrical hole face coaxial with the fastener axis, on the bracket side `mount_type` sets | Deterministic, but a proxy for "connected" (Q2). This is the condition M3 and M4 are paired with |
| Hole size (M5, M8) | `PASS`/`FAIL` per fastener: hole diameter inside a two-sided window from a cited size table (Q5); `SKIP` "no size source" without one | Kept apart from M5, so a missing size table leaves M3 and M4 meaningful |
| M6 material | `SKIP`: "judgement" | Alloy substitution is the maintainer's call |
| M7 manufacturable | `SKIP`: "judgement" | Same |
| M8 hole depth (threaded) | `PASS`/`FAIL`: length of the coaxial hole wall from where the fastener enters ≥ 1.5 D − 0.01 mm, D from a cited size table; unknown size → `SKIP`. Labelled "hole depth, not full thread" | A proxy: T2S asks for 1.5 D of full thread, but threads are not modelled |
| M8 seat (clearance) | `SKIP`: "flat seat not checked" | Not in scope for a first build |
| M8 tool access | `SKIP`: "no tool size given" | Unblocked if the maintainer answers draft question 2 |
| Render | Four views and the orbit, keep-out solids drawn translucent, fastener axes drawn | The render is the gate; a human decides (plan 001 §3) |

**Validity first.** Two more checks run before the table: **solid validity** and **one body**.
If either fails, M3, M4, M5, hole size and M8 report `SKIP` "validity or body count failed": a mass or overlap measured on a
broken solid means nothing. **The maintainer screens the same way.** On a 2026-12-31 entry
([nasa/T2S#7][t2s-7], a pull request) the maintainer reported geometry checks before any
analysis: mass, a single body, nothing in the keep-outs, every hole found at an accepted size.
The entry then stopped on a faulty solid in the STEP and on walls too thin for their mesh to run.

**Status, not green.** A run with M1 and M2 always `SKIP` is never green under this gauge's rule
(a `SKIP` is never green); the best verdict a T2S run can reach is `review`. The report states,
near its verdict: *these checks cover part of T2S's must-haves; passing them does not mean the
design passes the challenge.* The leaderboard's word for its own re-run is not echoed.

**Units and frame are assumed, then checked.** T2S fixes millimetres and one frame for the case.
The candidate's STEP unit is read, not assumed: a non-mm unit is converted, a missing or unknown
one fails. A frame check runs before the rest: every fastener location must lie inside the
candidate's bounding box grown by 5 mm (our margin, not T2S's), or the run fails.

## 2. Shape

Proposed default (Q6): **a `bench/` pair, like BENCH-MEP**, not a package subcommand.

- **`bench/t2s_facts.py` measures** with build123d (volume, bodies, validity, overlap volume,
  coaxial hole faces and their depths). It is a local tool, like `bench/ifc_facts.py`, so it
  adds no package dependency and leaves plan 001 §2's STL input contract unchanged.
- **`bench/t2s_checks.py` decides** in pure Python from the facts and the case: every `PASS`,
  `FAIL` and `SKIP` above. CI tests it with hand-written facts, including a known-bad case per
  check and an empty part.
- **The render** reuses `caxgauge check` on the candidate tessellated to STL. Preflight results
  on that STL test our own export, not the candidate, and are labelled so. The keep-out overlay
  (row D) needs a package change: the viewer loads one mesh today, so `check` and the viewer
  gain a second, translucent mesh. The input stays STL, so plan 001 §2 holds.
- **One verdict, not two.** The runner fails the run on any T2S `FAIL`, as `bench/run.sh` does
  for a failed IFC bound, and shows the T2S rows and the report sentence beside the render, so
  a T2S `FAIL` never sits next to a `review` report unflagged.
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
| **G0** | Owner approves this plan (or changes it), with answers to Q1–Q6. **Not given**: the owner asked for a proposed approach to starting (2027-01-01, Handoff, verbatim); Q5 answered; Q1–Q4 and Q6 open | Owner answers recorded here, verbatim |
| **G1** | Owner disk decision: where build123d installs (dev disk < 2 GB free). **Answered 2027-01-01**: `/tmp`, when row B starts (Handoff, verbatim) | Owner answer recorded; install location has ≥ 2 GB |
| **A** | Case reader, and the T2S checks report (`bench/t2s_checks.py` output) with every row as `SKIP` and the report sentence. **Built in draft PR #250, merges after G0.** Beyond the plan: a missing `schema_version` is refused too (optional upstream); types are strict (a number given as text is refused); a name-only material loads with no density, so when the case sets a mass limit M3 reports `SKIP` "no density in case"; step, box and cone obstacles are read with their geometry; `maximize_stiffness` without a mass limit is refused, as the schema requires | CI tests: a valid fixture loads; unknown version, missing field and unknown key in a strict block fail; the report lists every row; no "verified" |
| **B** | Validity, one body, unit and frame checks, M3 mass, M8 hole depth | CI tests on facts: known-good and known-bad per check; invalid solid → dependents `SKIP`; no limit → `SKIP`; unknown size → `SKIP`; a non-mm unit converts, an unknown unit fails; a fastener outside the grown box fails. Marked local test measures fixtures |
| **C** | M4 overlap, M5 hole faces, hole size; M3/M4 report `SKIP` unless M5 passes; the runner fails the run on any T2S `FAIL` | CI tests on facts: penetration deeper than the tolerance fails; touching passes; a hole outside the window fails; no size source → hole size `SKIP` with M3/M4 still judged; an empty part fails M5 and leaves M3/M4 `SKIP` |
| **D** | Render overlay (package change: a second, translucent mesh in `check` and the viewer): keep-outs, fastener axes | Marked browser test: the overlay shows in every view; a human looks at one real case's report |
| **E** | Docs: README, CONTRIBUTING, CHANGELOG, plan 001 row | Links and lint pass |

## 4. Open questions for the owner (asked at G0)

- **Q1. Build at all, and when?** After #97, or as an exception to the pause like BENCH-MEP?
- **Q1b. Input contract** (only if Q6 picks the subcommand). Plan 001 §2 locks the CAD input to
  an exported STL; a `caxgauge t2s` command taking STEP widens that, and plan 001 §2 would say so.
- **Q2. The M5 proxy.** A coaxial hole face on the right side, at an accepted size, stands in for
  "connected". Accept, or ask the maintainer how they judge M5 first?
- **Q3. Wait for the maintainer?** Post draft questions 1 and 2 first, so the slab and tool-space
  rows can be real checks instead of `SKIP`, or build with `SKIP` and revisit?
- **Q4. One real case in a marked test,** fetched at run time at the pinned commit (CC0), or
  synthetic fixtures only? Answered 2027-01-01: add one real case (see the Handoff).
- **Q5. Tolerances and size source.** All values here are ours, not T2S's. Keep-outs: judged on
  depth only, "the candidate meets no obstacle shrunk by 0.01 mm", with the overlap volume
  reported, not judged (a coincident mating face overlaps by a few mm³ of kernel noise). M8
  depth: 0.01 mm. Hole windows: T2S says close or normal fit for clearance, tap drill up to
  nominal for threaded, and names no standard, so a size table must be chosen and cited;
  without one, hole size reports `SKIP`.
- **Q6. `bench/` pair or package subcommand?** Proposed: `bench/`, as above.

## 5. Risks

- **False confidence.** Passing rows look like "passes the challenge". Mitigation: the report
  sentence; M1 and M2 always `SKIP`, so a T2S run never reads green; M3 and M4 `SKIP` unless M5
  passes; dependents `SKIP` on an invalid solid; any T2S `FAIL` fails the run.
- **Proxies.** M5 and M8 depth are stand-ins, labelled as such in the report.
- **Rule churn.** Pin the commit and `schema_version`; refuse unknown versions; one row to bump.
- **B-rep fragility.** OCP operations can fail on bad input; a failed measurement reports `FAIL`
  with the error, never `PASS`.
- **Scope creep.** No FEA, no generator, no submission tooling: those are out of scope for this gauge.

[t2s-7]: https://github.com/nasa/T2S/pull/7
