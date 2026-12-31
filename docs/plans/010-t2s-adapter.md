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

Per must-have, what this gauge could report:

| T2S rule | What the gauge would report | Why |
|---|---|---|
| M1 strength | `SKIP`: "needs FEA, not done here" | Plan 001 §2 keeps CAE "documented only, not built" |
| M2 first-mode floor | `SKIP`, same reason; `SKIP` "no floor in case" when the case has none | As M1 |
| M3 mass | `PASS`/`FAIL` against `max_mass`: candidate volume × the case density; `SKIP` when the case sets no limit | Deterministic; how the challenge counts inserts and bosses is not checked here yet |
| M4 keep-outs (solids) | `PASS`/`FAIL` on the overlap volume between candidate and obstacle solids, with a stated tolerance; counts toward green only if M5 passes too | An empty part passes a keep-out check (the same pairing as BENCH-MEP's no-clash rule, plan 001 §5) |
| M4 behind a slab | `SKIP`: "slabs not marked in the case files" | The STEP bodies carry generic names and the JSON doesn't list slabs; unblocked if the maintainer answers draft question 1 |
| M5 fasteners connected | `PASS`/`FAIL` per fastener: candidate material around each fastener's location; plus one connected solid | Deterministic, but the probe is a proxy; see open question Q2 |
| M6 material | `SKIP`: "judgement" | Alloy substitution is the maintainer's call |
| M7 manufacturable | `SKIP`: "judgement" | Same |
| M8 thread depth | `PASS`/`FAIL` for threaded holes: material length along the install axis ≥ 1.5 × nominal diameter | Deterministic ray test |
| M8 tool access | `SKIP`: "no tool size given" | Unblocked if the maintainer answers draft question 2 |
| Render | Four views and the orbit, keep-out solids drawn translucent, fastener axes drawn | The render is the gate; a human decides (plan 001 §3) |

**The maintainer screens the same way.** On a 2026-12-31 entry ([nasa/T2S#7][t2s-7]) the
maintainer reported geometry checks before any analysis: mass, a single body, nothing in the
keep-outs, every hole found at an accepted size. The entry then stopped on a faulty solid in the
STEP and on walls too thin for their mesh to run. So two cheap checks belong in row B as well:
**one body** and **solid validity** (a failed validity check reports `FAIL`, never `PASS`). Hole
size per fastener belongs with M5 in row C.

The report states, near its verdict: *these checks cover part of T2S's must-haves; passing them
does not mean the design passes the challenge.* The leaderboard's word for its own re-run is not
echoed.

## 2. Shape

- **A new subcommand, not a change to `check`.** `caxgauge t2s CASE_DIR CANDIDATE.step [--out DIR]`
  reads the case, tessellates the candidate to STL in the report directory, runs the existing
  preflight and render on that STL, and adds the T2S rows above. `check` keeps its STL contract
  unchanged.
- **STEP and B-rep work sit behind the existing `cad` extra** (`build123d`). Without it, `t2s`
  exits with a clear message; nothing in the core path changes. Overlap volume, thread depth and
  the M5 probe use B-rep operations, not mesh booleans, so no new dependency is added.
- **The case reader is strict on what it uses** (a pydantic model of the fields above) and refuses
  a `schema_version` it doesn't know, because the rules went from v0.54 to v0.57 in three
  days.
- **No T2S files are committed.** Tests use small fixtures we build ourselves (a slab, a box
  obstacle, a plate with holes). A marked end-to-end test may fetch one case at the pinned commit
  into a scratch directory at run time, not into the repo.

## 3. Rows

Each row is one topic PR, TDD first (the failing test, then the code), reviewed by one fresh
reviewer and merged on green CI.

| Row | What | Done when |
|---|---|---|
| **G0** | Owner approves this plan (or changes it) | Owner answer recorded here, verbatim |
| **G1** | Owner disk decision: where the `cad` extra installs (dev disk < 2 GB free) | Owner answer recorded; install location has ≥ 2 GB |
| **A** | Case reader: pydantic model, strict, known `schema_version` only | Tests: a valid fixture loads; unknown version, missing field and unknown key in a strict block fail |
| **B** | Mass (M3), thread depth (M8 part), one body, solid validity | Tests: known-good and known-bad fixtures per check; no limit → `SKIP`; two bodies and an invalid solid each fail |
| **C** | Keep-out overlap (M4 solids) paired with fastener connection (M5), including hole size per fastener | Tests: overlap fails; touching passes; a wrong hole size fails; an empty part fails M5, so M4 doesn't count toward green |
| **D** | `caxgauge t2s` wiring, the `SKIP` rows for M1, M2, M4-slab, M6, M7, M8-tool, and the report sentence | Tests: report has every T2S row; no "verified"; without the `cad` extra the command exits non-zero with a message |
| **E** | Render overlay: keep-outs translucent, fastener axes | Marked browser test: the overlay shows in every view; a human looks at one real case's report |
| **F** | Docs: README, CONTRIBUTING (CLI and the `cad` extra), CHANGELOG, plan 001 row | Links and lint pass |

## 4. Open questions for the owner (asked at G0)

- **Q1. Build at all, and when?** After #97, or as an exception to the pause like BENCH-MEP?
- **Q1b. Input contract.** Plan 001 §2 locks the CAD input to an exported STL. `t2s` takes a
  STEP and tessellates it before the existing checks; approving this plan widens that locked
  decision for this one subcommand, and plan 001 §2 would say so.
- **Q2. The M5 probe.** "Material around each fastener's location" is a proxy. Proposed: a ring
  of sample points at 1.5 × the nominal radius, in the plane at the fastener's location, at least
  three quarters of them inside the candidate. Accept, or ask the maintainer how they judge M5?
- **Q3. Wait for the maintainer?** Post draft questions 1 and 2 first, so the slab and tool-space
  rows can be real checks instead of `SKIP`, or build with `SKIP` and revisit?
- **Q4. One real case in a marked test,** fetched at run time at the pinned commit (CC0), or
  synthetic fixtures only?

## 5. Risks

- **False confidence.** A green T2S row set looks like "passes the challenge". Mitigation: the
  report sentence above; M1/M2 always `SKIP`; M4 counts only with M5.
- **Rule churn.** Pin the commit and `schema_version`; refuse unknown versions; one row to bump.
- **B-rep fragility.** OCP booleans can fail on bad input; a failed operation reports `FAIL` with
  the error, never `PASS`.
- **Scope creep.** No FEA, no generator, no submission tooling: those are out of scope for this gauge.

[t2s-7]: https://github.com/nasa/T2S/issues/7
