---
title: Glossary — the terms this repo uses
purpose: Short definitions of the project's own terms, each pointing to the document that owns it
created: 2026-12-27
updated: 2026-12-27
validated_links: 2026-12-27
status: reference — the linked documents win where they and this list differ
---

# Glossary

One line per term, in our own words. The linked document owns each term; if this list and that
document disagree, the document is right and this list needs fixing.

## The gauge

- **CAx** — umbrella for CAD (design), CAE (analysis) and CAM (manufacturing). This repo checks
  exported CAD and, later, BIM; CAE only informs a human ([plan §1](plans/001-v0.md#1-goal),
  [§2](plans/001-v0.md#2-locked-decisions)).
- **Inclusion test** — a check may gate only if it measures the artifact directly; anything
  resting on a chain of judgements (a CAE result, a building-code reading) may only inform
  ([plan §1](plans/001-v0.md#1-goal)).
- **Preflight** — the cheap deterministic checks run first: the mesh is watertight, its extents
  and volume sit inside the bounds given, and it loads in a browser. Necessary, not sufficient
  ([plan §3](plans/001-v0.md#3-the-approach)).
- **Render** — the automatic multi-view images of the part. The primary gate: a human looks at
  them and decides ([plan §3](plans/001-v0.md#3-the-approach)).
- **Verdict** — one of `fail` (a check failed, exit 1), `review` (nothing obviously broken; a
  human decides, exit 0) or `preflight-only` (nothing failed but there was no render, exit 3).
  There is no "pass" ([README](../README.md#how)).
- **`SKIP`** — what a check reports when it had nothing to check against, such as a missing
  bound or no browser. It never counts as `PASS` ([README](../README.md#how)).
- **Bound** — a limit the caller supplies: `--envelope` (maximum extents) or `--volume-band`
  (a minimum and a maximum volume). Without one, the check it feeds is `SKIP`
  ([README](../README.md#how)).
- **Two-sided window** — a bound with both a minimum and a maximum, like the volume band or a
  clearance between mating parts; never a minimum alone
  ([plan §3](plans/001-v0.md#3-the-approach)).
- **Silent fusion loss** — a boolean union that drops a feature without any error. A volume
  band can catch it; a watertight check can't ([plan §3](plans/001-v0.md#3-the-approach)).
- **VLM** — a vision-language model. Here it may only annotate a render; it never gates, and
  the gauge works with none configured ([plan §3](plans/001-v0.md#3-the-approach)).

## Report aids (never checks)

- **Orbit** — an interactive 3D view beside the images (`--orbit`), off by default; it shows no
  verdict ([README](../README.md#how), [viewer
  README](../src/caxgauge/viewer/README.md)).
- **Intent table** — the features the design claims to have (`--intent`), shown as claimed and
  not checked ([README](../README.md#how)).
- **Section view** — one extra image of the part cut by a plane (`--section`)
  ([README](../README.md#how)).
- **Source pane** — the part's design script shown beside the renders (`--source`)
  ([README](../README.md#how)).

## Benchmark

- **Rubric** — the fixed accept / reject / unsure scale for every human judgement here, set
  before labelling ([rubric](../bench/rubric.md)).
- **Benchmark pilot** — 30 parts generated with build123d and with OpenSCAD, to compare the
  two ([plan §5](plans/001-v0.md#5-roadmap)).
- **Blind labels** — the owner's rubric labels for the pilot, made from anonymous renders and
  the brief's prompt only: no tool name, script or check results; issue #97
  ([`bench/blind.py`](../bench/blind.py)).

## Plan vocabulary

- **M1, M2, M3** — the v0 milestones: scaffold, the honest gate, adoption on real parts. **M4**
  (regression checks) comes after v0 ([plan §5](plans/001-v0.md#5-roadmap)).
- **MB** — the BIM preflight on IFC files, started only when real data arrives
  ([plan §13](plans/001-v0.md#13-mb--bim-preflight-ifc-data-gated)).
- **BENCH** — the benchmark rows of the plan's roadmap ([plan §5](plans/001-v0.md#5-roadmap)).
- **Rank: adjacent (low)** — a landscape entry worth knowing that changes no plan decision.
  Only an entry that changes one ranks high ([landscape](reference/landscape.md)).

## Outside terms

- **IFC** — Industry Foundation Classes, the open buildingSMART format for building models.
  The gauge's BIM input (IFC2x3, IFC4, IFC4.3) ([plan §2](plans/001-v0.md#2-locked-decisions)).
- **IDS** — Information Delivery Specification, buildingSMART's format for checkable
  requirements on an IFC model ([BIM landscape](reference/landscape-bim.md)).
- **Bonsai** — the open-source IFC authoring tools on Blender, built with IfcOpenShell
  ([BIM landscape](reference/landscape-bim.md)).
- **MCP** — Model Context Protocol, an open protocol through which an AI assistant calls
  outside tools. Several CAD, CAE and BIM vendors and communities ship MCP servers
  ([vendor AI](reference/vendor-ai.md)).
- **STL** — a triangle-mesh file format. The gauge's CAD input: an exported mesh, Z-up, in mm,
  not a build script ([README](../README.md#how)).
