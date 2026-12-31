---
title: Landscape decisions — what this project adopts, rejects, holds and ranks
purpose: The gauge's own decisions about the CAx landscape, kept here after the research moved to ai-agents-research
status: decisions — dated; each entry's facts live in the research copy it links to (nasa/T2S excepted, §3.2)
---

# Landscape decisions

This file holds what **this project** decided about the CAx landscape: verdicts, ranks, what we
adopt or reject, and the effect on the plan. The research itself lives in ai-agents-research,
folder [`docs/non-cc/cax/`][aires]. The research copies there are neutral: they state what each
tool, paper or vendor does. This file is the input of `make graph` (the
[entry index](#entry-index) below).

**How to read a rank** ([ranking rule](#3-competitive-landscape), owner 2026-11-14): entries
adjacent to the project's scope are kept, marked **Rank: adjacent (low)**. Only an entry that
changes a plan decision ranks high. In the entry index, "not stated" means the entry gave no
rank.

The "Lines" citations in §3 and §6 point into files as they stood before the research moved;
see [Provenance](#provenance).

Verdicts were **re-checked against the render-first reframe** on 2026-07-23: several entries had
recorded adoptions that the red-team (plan 001 §3.1) later killed, and where a technique was
rejected, that is stated. Star counts rot; the verdicts are the durable part.

## 1. Why the model is advisory

The evidence that VLM spatial judgment cannot be trusted ([research §1][a-s1]) is the
load-bearing evidence for the whole project: it is why the model is advisory and the human
decides.

## 2. Mitigations — what we adopt, and what the red-team rejected

**Corrected 2026-07-23.** The pre-red-team version of this table recorded "Yes" against
the bounded auto-critique loop, the revert-on-break guard and the iteration cap. All three
were killed: a deterministic gate that is authoritative-but-blind, with revert-on-break,
*selects for gaming* (an honest fix that risks a deterministic regression gets discarded;
a numerically-safe hack survives). See [plan 001](plans/001-v0.md) §3.1. Results and sources
per technique: [research §2][a-s2].

| Technique | Verdict |
|---|---|
| Render + VLM verify loop | **Split.** Render adopted — and *promoted* to the primary gate (M2). The VLM *verify loop* rejected; the VLM annotates only |
| Visual self-refinement | **Adopted human-driven only.** Iteration is a human looking at the render, not an autonomous refine loop |
| Revert-on-break guard | **REJECTED.** Selects for gaming against a blind gate. Retained only as regression *reporting* (`verify/regression.py` diffs vs last-good and surfaces it; it never auto-reverts) |
| Iteration cap = 3 | **Moot.** There is no auto-loop to cap. The finding still supports keeping the human in the loop |
| Solver-grounded validation | **Downgraded from "the core thesis" to one cheap layer.** Deterministic checks are necessary, not sufficient — they are blind to the dominant defect class |
| Constraint-status post-training | Assess later |
| Retrieval of parametric templates | Assess later |
| Correction accuracy | Reference |
| Simulation in the loop | Defer to CAE leg |

**Cross-domain corroboration, 2026-09-10.** Text2BIM, a BIM generator checked by a rule
engine, caps its automated fix loop at 3 iterations before falling back to a human. The
iteration-cap finding is corroborated twice, not a CAx-specific artifact.

## 3. Competitive landscape

**Ranking (owner 2026-11-14):** entries adjacent to the project's scope are kept, marked
**Rank: adjacent (low)**. Only an entry that changes a plan decision ranks high.

### Entry index

One row per named entry of §3.1–§3.8. Dates and ranks are copied from each entry's own wording
as it stood here on 2026-12-27 (later rows: as added); "not stated" means the entry gave none. §3.8 is ranked adjacent
(low) as a whole, in its intro. The § link opens the section of the research copy (§3.8: the
videos file in this repo; nasa/T2S: its own repo, pinned to the commit read, as no research copy
holds it yet). `make graph` builds one node per row.

| Entry | § | Added or read at source | Rank |
|---|---|---|---|
| build123d | [§3.1][a-s31] | not stated | not stated |
| OpenSCAD | [§3.1][a-s31] | not stated | not stated |
| CadQuery | [§3.1][a-s31] | not stated | not stated |
| FreeCAD Python API | [§3.1][a-s31] | not stated | not stated |
| pythonocc-core | [§3.1][a-s31] | not stated | not stated |
| Onshape API | [§3.1][a-s31] | not stated | not stated |
| Blender bpy | [§3.1][a-s31] | 2026-11-11 (checked) | not stated |
| Rhino (rhino3dm / Compute) | [§3.1][a-s31] | 2026-11-11 (checked) | not stated |
| SolidPython | [§3.1][a-s31] | not stated | not stated |
| Fusion 360 API | [§3.1][a-s31] | not stated | not stated |
| Zoo / KittyCAD | [§3.2][a-s32] | not stated | not stated |
| AdamCAD | [§3.2][a-s32] | not stated | not stated |
| Backflip AI | [§3.2][a-s32] | not stated | not stated |
| CAD-Assistant | [§3.2][a-s32] | not stated | not stated |
| cad-agent | [§3.2][a-s32] | not stated | not stated |
| openscad-agent | [§3.2][a-s32] | not stated | not stated |
| BlenderLLM | [§3.2][a-s32] | not stated | not stated |
| ScadLM | [§3.2][a-s32] | not stated | not stated |
| MecAgent | [§3.2][a-s32] | 2026-11-14 (re-read) | adjacent (low) |
| Leo AI | [§3.2][a-s32] | 2026-11-24 (read at source) | adjacent (low) |
| jdilla1277/agentcad | [§3.2][a-s32] | 2026-07-25 (sweep) | not stated |
| flowful-ai/cad-skill | [§3.2][a-s32] | 2026-07-25 (sweep) | not stated |
| drawing-agent.com | [§3.2][a-s32] | 2026-07-25 (sweep) | not stated |
| CADSmith | [§3.2][a-s32] | 2026-07-25 (sweep) | not stated |
| rawwerks/VibeCAD, mfranzon/render, mitsuhiko/agent-stuff | [§3.2][a-s32] | 2026-07-25 (sweep) | not stated |
| EdwinjJ1/3d-print-skill | [§3.2][a-s32] | 2026-07-25 (sweep) | not stated |
| microsoft/CADFusion | [§3.2][a-s32] | 2026-09-10 (sweep) | not stated |
| CAD-Judge | [§3.2][a-s32] | 2026-09-10 (sweep) | not stated |
| AutoBrep | [§3.2][a-s32] | 2026-09-10 (sweep) | not stated |
| CAD-Llama | [§3.2][a-s32] | 2026-09-10 (sweep) | not stated |
| CADmium | [§3.2][a-s32] | 2026-09-10 (sweep) | not stated |
| OpenECAD | [§3.2][a-s32] | 2026-09-10 (sweep) | not stated |
| GeoCAD | [§3.2][a-s32] | 2026-09-10 (sweep) | not stated |
| LEAP71 (PicoGK) | [§3.2][a-s32] | 2026-09-19 (updated 2026-12-18) | adjacent (low) |
| Steenken case study, ABS housing (with his LinkedIn post) | [§3.2][a-s32] | 2026-10-09 | not stated |
| Steenken's earlier run, Pi 4 housing in Fusion | [§3.2][a-s32] | 2026-10-11 | not stated |
| SolidCraft | [§3.2][a-s32] | 2026-10-19 | not stated |
| Molitor, the incumbents' AI race (LinkedIn) | [§3.2][a-s32] | 2026-10-23 | not stated |
| Molitor follow-up, partnership map | [§3.2][a-s32] | 2026-11-12 | not stated |
| PhysicsX Ai.rplane | [§3.2][a-s32] | 2026-11-12 | not stated |
| The map's in-scope names, audited | [§3.2][a-s32] | 2026-11-12 | not stated |
| AVEVA | [§3.2][a-s32] | 2026-11-12 (block date) | not stated |
| Hexagon | [§3.2][a-s32] | 2026-11-12 (block date) | not stated |
| Molitor's whitepaper | [§3.2][a-s32] | 2026-11-12 | not stated |
| OpenAI on AI for hardware engineering | [§3.2][a-s32] | 2026-11-12 | not stated |
| tanishqbhattad/rhino-mcp | [§3.2][a-s32] | 2026-10-26 | not stated |
| Rhino beyond rhino-mcp | [§3.2][a-s32] | 2026-11-11 | not stated |
| Blender: headless is easy, the domain is still wrong | [§3.2][a-s32] | 2026-11-11 | not stated |
| Trace (buildwithtrace.com) | [§3.2][a-s32] | 2026-10-09 | not stated |
| KiCad and Fusion electronics (PCB beyond Trace) | [§3.2][a-s32] | 2026-11-11 | not stated |
| Altium file-format post (ECAD and LLM-workability) | [§3.2][a-s32] | 2026-11-25 | adjacent (low) |
| EPLAN, QElectroTech and EPLAN MCP servers (electrical CAE) | [§3.2][a-s32] | 2026-12-24 | adjacent (low) |
| BenchCAD 2.0 | [§3.2][a-s32] | 2026-11-12 | not stated |
| NVIDIA-Omniverse/simready-central | [§3.2][a-s32] | 2026-11-12 | not stated |
| MeltFlex | [§3.2][a-s32] | 2026-11-12 | not stated |
| Kyrall | [§3.2][a-s32] | 2026-11-12 | not stated |
| SOMA | [§3.2][a-s32] | 2026-11-23 | adjacent (low) |
| Agentic AI in Engineering and Manufacturing (MIT-funded interview study) | [§3.2][a-s32] | 2026-11-23 | adjacent (low) |
| matchline | [§3.2][a-s32] | 2026-11-23 | adjacent (low) as a tool, but it changes a positioning claim |
| Solvaix | [§3.2][a-s32] | 2026-11-23 (updated 2026-12-18) | adjacent (low) |
| Sculta (formerly Forma) | [§3.2][a-s32] | 2026-12-18 | adjacent (low) |
| HappyCAD | [§3.2][a-s32] | 2026-12-18 | adjacent (low) |
| USDCraft v2 | [§3.2][a-s32] | 2026-12-18 | adjacent (low) |
| Forgis, control programs written by Claude Code (LinkedIn) | [§3.2][a-s32] | 2026-12-18 | adjacent (low) |
| Duygun, factory plan graded by a frozen simulation (LinkedIn) | [§3.2][a-s32] | 2026-12-18 | adjacent (low) |
| Molitor's videos on fragmented engineering tools | [§3.2][a-s32] | 2026-12-18 | adjacent (low) |
| acikyol/agent-cad-skill | [§3.2][a-s32] | 2026-12-26 | adjacent (low) |
| A-G0D/cad-agent | [§3.2][a-s32] | 2026-12-26 | adjacent (low) |
| AryaVora621/agentcad | [§3.2][a-s32] | 2026-12-26 | adjacent (low) |
| shpigford/nurb | [§3.2][a-s32] | 2026-12-26 | adjacent (low) |
| TiElixir/blender-anything | [§3.2][a-s32] | 2026-12-27 | adjacent (low) |
| HKUDS/CLI-Anything | [§3.2][a-s32] | 2026-12-27 | adjacent (low) |
| earthtojake/text-to-cad | [§3.3][a-s33] | 2026-07-20 (analysed; figures re-verified 2026-07-25) | not stated |
| jdilla1277/agentcad (closest on thesis) | [§3.4][a-s34] | 2026-07-25 (found by sweep) | not stated |
| ahujasid/mcp-for-blender (was blender-mcp) | [§3.5][a-s35] | not stated | not stated |
| neka-nat/freecad-mcp | [§3.5][a-s35] | not stated | not stated |
| RobertCoop/openscad-mcp (was quellant/openscad-mcp) | [§3.5][a-s35] | not stated | not stated |
| hedless/onshape-mcp | [§3.5][a-s35] | not stated | not stated |
| pzfreo/build123d-mcp | [§3.5][a-s35] | not stated | not stated |
| daobataotie/CAD-MCP | [§3.5][a-s35] | not stated | not stated |
| Claude for Fusion (Autodesk official MCP connector) | [§3.5][a-s35] | 2026-09-10 (found) | not stated |
| Community Fusion-MCP servers (8+) | [§3.5][a-s35] | 2026-09-10 (same sweep) | not stated |
| Claude for Manufacturing | [§3.5][a-s35] | 2026-11-14 | adjacent (low) |
| Siemens Designcenter MCP server | [§3.5][a-s35] | 2026-12-18 | not stated |
| Vendor and CAE agent tooling in `vendor-ai.md` and `cae.md` (pointer) | [§3.5][a-s35] | 2026-12-26 | adjacent (low) |
| Revit 2027 MCP server and community Revit tools | [§3.5][a-s35] | 2026-09-19; wording settled 2026-12-26 | not stated |
| revit-mcp / revit-mcp-server | [§3.5][a-s35] | 2026-09-19 (block date) | not stated |
| Mira (pirros.com) | [§3.5][a-s35] | 2026-09-19 (block date) | not stated |
| BIBIM (SquareZero-Inc/bibim-revit) | [§3.5][a-s35] | 2026-09-19 (block date) | not stated |
| ArchiLabs | [§3.5][a-s35] | 2026-09-19 (block date) | not stated |
| Claude computer use | [§3.6][a-s36] | 2026-12-27 (re-read) | not stated |
| OpenAI CUA / Operator | [§3.6][a-s36] | 2026-12-27 (re-read) | not stated |
| UI-TARS-2 | [§3.6][a-s36] | 2026-12-27 (re-read) | not stated |
| Agent S3 | [§3.6][a-s36] | 2026-12-27 (re-read) | not stated |
| OmniParser v2 | [§3.6][a-s36] | 2026-12-27 (re-read) | not stated |
| Free alternatives to Revit for an agent BIM track (IfcOpenShell, ifc-lite, others) | [§3.7][a-s37] | 2026-10-26 | not stated |
| Constor | [§3.7][a-s37] | 2026-11-14 | adjacent (low) |
| Moving Atoms | [§3.7][a-s37] | 2026-12-18, re-checked 2026-12-27 | adjacent (low) |
| S2Bench | [§3.7][a-s37] | 2026-12-27 | adjacent (low) |
| ClearEdge3D Verity, FormFaber | [§3.7][a-s37] | 2026-12-27 | adjacent (low) |
| Gaussian splatting | [§3.7][a-s37] | 2026-12-27 | adjacent (low) |
| Gradon | [§3.7][a-s37] | 2026-12-18 | adjacent (low) |
| Awesome-AECO | [§3.7][a-s37] | 2026-12-18 | not stated |
| ArchLang | [§3.7][a-s37] | 2026-11-15 | adjacent (low) |
| IfcOpenShell 0.9.0 + trimesh | [§3.7][a-s37] | 2026-10-06 (section heading) | not stated |
| ifcopenshell.validate, IfcClash, IfcTester | [§3.7][a-s37] | 2026-10-06 (section heading) | not stated |
| ifcopenshell.util.shape (quantity takeoff) | [§3.7][a-s37] | 2026-10-06 (section heading) | not stated |
| Licences: ifcopenshell, ifcclash, ifctester, bcf-client | [§3.7][a-s37] | 2026-10-06 (section heading) | not stated |
| trimesh | [§3.7][a-s37] | 2026-10-06 (section heading) | not stated |
| IDS 1.0 (buildingSMART) | [§3.7][a-s37] | 2026-10-06 (section heading) | not stated |
| buildingSMART Validation Service | [§3.7][a-s37] | 2026-10-06 (section heading) | not stated |
| Autodesk/revit-ifc | [§3.7][a-s37] | 2026-10-06 (section heading) | not stated |
| APS Model Derivative (.rvt to IFC) | [§3.7][a-s37] | 2026-10-06 (section heading) | not stated |
| web-ifc-three | [§3.7][a-s37] | 2026-10-06 (section heading) | not stated |
| APS pricing | [§3.7][a-s37] | 2026-10-06 (section heading) | not stated |
| CODE-ACCORD | [§3.7][a-s37] | 2026-10-06 (section heading) | not stated |
| AutoCAD and Revit logs as evidence (§3.7.2) | [§3.7][a-s37] | 2026-11-15 (researched) | adjacent (low) |
| Blender + Bonsai MCP bridges | [§3.7][a-s37] | 2026-12-26 | adjacent (low) |
| MutinyBIM | [§3.7][a-s37] | 2026-12-26 | adjacent (low) |
| Bonsai's own pages (three apps, Blender 5.1 limit) | [§3.7][a-s37] | 2026-12-27 | adjacent (low) |
| flinker ifc-mcp | [§3.7][a-s37] | 2026-12-26 | adjacent (low) |
| Agent-CAD videos on YouTube | [§3.8][s38] | 2026-11-22 (section heading) | not stated |
| YouTube Data API (captions) | [§3.8][s38] | 2026-11-22 (section heading) | not stated |
| youtube-transcript-api | [§3.8][s38] | 2026-11-22 (section heading) | not stated |
| Supadata and SearchAPI.io | [§3.8][s38] | 2026-11-22 (section heading) | not stated |
| media.ccc.de | [§3.8][s38] | 2026-11-22 (section heading) | not stated |
| Thingi10K | [§3.8][s38] | 2026-11-22 (section heading) | not stated |
| Thingiverse | [§3.8][s38] | 2026-11-22 (section heading) | not stated |
| Printables | [§3.8][s38] | 2026-11-22 (section heading) | not stated |
| Fusion 360 Gallery | [§3.8][s38] | 2026-11-22 (section heading) | not stated |
| QuickTube | [§3.8][s38] | 2026-11-22 (tried) | not stated |
| nasa/T2S (Text-to-Structure Design Challenge) | [§3.2][t2s] | 2026-12-31 (read at source) | adjacent (low) |

### Decision-bearing entries

Owner decisions and plan changes are listed here. Adoptions and readings for other entries are
in the sections below (for example text-to-cad's checks in §3.3, agentcad's `is_valid` in §3.4,
Trace's exit codes in §3.2). An entry named only in the entry index has no landscape reading
recorded here; where plan 001 uses one (trimesh is a core dependency, for example), the plan is
the record.

| Entry | § | Why it bears on a decision | Recorded in |
|---|---|---|---|
| Ranking rule | §3 | Adjacent entries kept, ranked low | owner 2026-11-14 |
| S2Bench | §3.7 | Outside evidence that a close geometric fit is not sufficient; we already keep known-bad controls | owner 2026-12-27: cite it, adjacent (low) |
| Bonsai's own pages | §3.7 | Cited at source; effect none | owner 2026-12-27 (CHANGELOG) |
| Leo AI | §3.2 | Same move as our bands and controls, nothing new to adopt; its simulation stays inform-only | plan 001 (#133) |
| LEAP71 | §3.2 | Unit-typed quantities: a design note, not a dependency | plan 001 (#120) |
| SOMA | §3.2 | Prior art for row VIEWS (section tool); GPL-3.0, copy nothing | plan 001, plan 007 |
| MIT interview study | §3.2 | Supports §3.1's red-team reading; effect none | plan 001 (#122) |
| matchline | §3.2 | Changes a positioning claim: `not_checked` = `SKIP` is no longer unique to us | plan 001 (#132), §12 item 7 |
| Solvaix | §3.2 | Self-review is what §3.1 rules out as sufficient; effect none | plan 001 (#132) |
| Moving Atoms | §3.7 | Per-element idea sound for row MB; effect none | plan 008 (closed) |
| Altium post | §3.2 | Owner lead; changes nothing | plan 004 (closed) |
| nasa/T2S | §3.2 | Machine-readable bracket requirements with keep-out geometry, and organisers who re-run every entry's analysis | owner 2026-12-31: record it; draft questions for owner review; plan an adapter from T2S case files to gauge checks, no code |

### 3.1 Backend decision

Facts per tool: [research §3.1][a-s31].

| Tool | Verdict | Why |
|---|---|---|
| **build123d** | **Adopt — primary** | Apache-2.0, headless, Pythonic; already the estate standard in both consumer repos |
| **OpenSCAD** | **Adopt — fallback** | Headless CLI export; already the fallback in `so101` |
| CadQuery | Assess | Apache-2.0, larger LLM training corpus than build123d — revisit if codegen quality disappoints |
| FreeCAD Python API | Assess | `FreeCADCmd --console` headless; verbose, less training data |
| pythonocc-core | Assess | Low-level OCCT escape hatch |
| Onshape API | Assess | REST is tool-calling friendly; FeatureScript is niche/proprietary |
| Blender bpy | Hold | Mesh/procedural, not parametric BREP — wrong domain for manufacturing CAD. Headless is not the blocker (checked 2026-11-11, §3.2) |
| Rhino (rhino3dm / Compute) | Hold | No free headless path: Rhino 8 does not support Linux, Compute is billed per core-hour (checked 2026-11-11, §3.2) |
| SolidPython | Hold | Transpiles to OpenSCAD; no advantage over using build123d directly |
| Fusion 360 API | Hold | Desktop-app dependent; new Automation API is metered and thin on training data |

### 3.2 Adjacent projects

Facts per project: [research §3.2][a-s32]. Overlap with this project, as rated here:

| Project | Overlap |
|---|---|
| Zoo / KittyCAD | High on capability, low on verification |
| AdamCAD | Medium |
| Backflip AI | Medium, adjacent problem |
| CAD-Assistant | High conceptual overlap |
| cad-agent | **Highest overlap** |
| openscad-agent | **Highest overlap** |
| BlenderLLM | Low |
| ScadLM | Low, but a cautionary data point |
| MecAgent | Medium. Rank: adjacent (low) |
| Leo AI | Medium. Rank: adjacent (low) |
| jdilla1277/agentcad | **Highest — see §3.4** |
| flowful-ai/cad-skill | High |
| drawing-agent.com | Medium |
| CADSmith | Medium-high conceptually |
| VibeCAD · mfranzon/render · mitsuhiko/agent-stuff | Medium |
| EdwinjJ1/3d-print-skill | Low-medium |
| microsoft/CADFusion | Generation-side; its train-time visual-feedback loop has the shape of the rejected auto-loop (§2) |
| CAD-Judge | Highest relevance of the 2026-09-10 sweep: a verification-side model, this project's own lane. Check code and weights before relying on it |
| AutoBrep | Generation-side; confirms the field chases the defect class our preflight checks |
| CAD-Llama, CADmium, GeoCAD | Generation-side |
| OpenECAD | Generation-side; no LoRA model for CAD *verification* yet |
| nasa/T2S | Low. Rank: adjacent (low). A design challenge, not a tool; see the note below the per-entry decisions |

**Honest read, corrected 2026-07-25.** The differentiator is **one thing, and it is thin**: the
epistemic framing. Generate-render-self-correct is commodity, and so is deterministic geometry
checking. No project found in the sweeps up to 2026-07-25 labelled a passing check
necessary-but-not-sufficient or reported an unsupplied bound as `SKIP` rather than passing.
*Scoped since:* the idea that a tool's "ok" is no evidence of the right part is not ours alone
(The Stack Underflow, §3.8); matchline blocks a publish on a check it could not run, the same
idea as `SKIP`, never `PASS` (2026-11-23); two skills in the 2026-12-26 re-sweep state close
versions of the necessary-not-sufficient label. Only `agentcad` and `cad-skill` combine render
and checks; that combination is the thesis, and it is occupied. The consequence is not "stop":
*the honesty is the product*, so weakening it (plan 001 §3.1 LOSES-IFF) leaves a redundant tool,
not a weaker one. Positioning stays estate-first (plan 001 §2). None of the generation-side
entries changes the backend choice (§3.1) or reopens the rejected auto-loop (§2).

Per-entry decisions (Lines: [adjacent at e8c2104][g-adj]):

| Entry | Decision here | Lines |
|---|---|---|
| LEAP71 / PicoGK | Unit-typed quantities and the oracle pattern are design notes for this gauge, not a dependency. PicoGK ruled out as a backend (C#, Python 3.12). Effect none | 114-169 |
| Injection-mold lead | Supports our thesis; draft angle (declared pull direction, else `SKIP`) and document/model consistency (declared vs. counted features) are possible future checks, sink marks inform-only; no trigger | 185-193 |
| Steenken | Process-dependent checks stay future declared-bound work | 206-212 |
| SolidCraft | Nothing to adopt; the gauge takes its STL unchanged | 221-223 |
| Molitor whitepaper | Same family as our preflight; its auto-critique pattern is what our honesty rule rejects | 293-299 |
| rhino-mcp / Rhino | States our premise; not a benchmark track under the owner's free-tools bar | 318-336 |
| Blender agents | Do not move the §3.1 Hold; corrects one BIM point in §3.7 | 340-346 |
| Trace (PCB) | Not usable as consumer or component; three prior-art ideas; mirror its exit codes (M2). Out of scope unless a PCB track starts | 364-382 |
| KiCad | A PCB track is feasible through the CLI; not started, no trigger | 384-402 |
| File-format post (Altium) | Changes nothing; the post is no trigger, the owner decides | 426-431 |
| EPLAN | Changes nothing; QElectroTech is the candidate if electrical scope ever arises | 469-475 |
| SimReady | Out of scope, no action | 553-557 |
| Kyrall | Same pattern our red-team rejected; medium overlap | 599-605 |
| SOMA | Three contrasts with our rules; its section tool is prior art for row VIEWS, if the M3 table calls for a section view; it checks its own output, so it isn't a consumer and hasn't asked (ADOPT's trigger); GPL-3.0, copy nothing; effect none | 625-640 |
| MIT interview study | Supports §3.1's reading; effect none | 657-661 |
| matchline | `not_checked` = `SKIP` is no longer unique; we stay measure-only; prior art for MB. Plan 001 §12 item 7 updated, no other decision changes | 665-700 |
| Solvaix | Self-review is what §3.1 rules out as sufficient; a fixed check and a model report belong apart. Effect none | 702-734 |
| Sculta | Does not replace an independent check; GPL bars copying; effect none | 740-747 |
| Agents-and-checks group (USDCraft v2, Forgis, Duygun, Molitor videos) | All adjacent (low); none changes the plan. USDCraft v2's self-improving loop may edit its own tests, which is why this repo rules out self-critique loops | 757-768 |
| Marketplace re-sweep 2026-12-26 | All adjacent (low). AryaVora agentcad's licence rules out reusing its code here. Near plan 001 §12 item 7; no decision changes; the honesty rules stay | 782-812 |
| CLI-Anything, blender-anything | Adjacent (low); tagging idea only, not planned; effect none | 826-848 |

**nasa/T2S, the Text-to-Structure Design Challenge** (read at source 2026-12-31, v0.57 at
[`ada84a9`][t2s]; no research copy holds it yet, so only the facts that bear on a decision are
here). NASA Goddard published 18 real spacecraft bracket problems from its Evolved Structures
work ([challenge README][t2s-ch], line 5; [repo README][t2s-readme], line 11). Each case gives the requirements in the repo's own JSON format (fasteners, carried masses,
load factors, material, limits, objective) and the keep-out volumes as a STEP file. A design must
meet eight must-haves: strength, a first-mode floor and a mass limit where the case sets them,
keep-outs, every fastener connected, material, manufacturable, installable. Passing designs rank
by mass, or by first mode within the mass limit. Entries arrive through an issue form only; the
maintainer re-runs the stress and modal analysis and lists the re-run numbers, not the entrant's.
The dataset is CC0, the schemas Apache-2.0. Rank: adjacent (low). What bears on this project:

- **Outside support for the premise** (plan 001 §3.1): the challenge ranks on its own re-run
  of each entry's analysis, not on the entrant's numbers.
- **Requirements a check can read, in part.** Mass, fastener connection and overlap with the
  keep-out solids could be checked deterministically against the case files. The rule against
  material behind a mounting slab needs the slabs identified first: the case files don't mark
  them. Strength and first mode need FEA, which this gauge does not do (plan 001 keeps CAE
  documented only), so any T2S check here would report them `SKIP`. An empty part would pass a
  keep-out check, so that result means something only alongside the fastener check.
- **Not a benchmark for this repo yet.** BENCH-3 (the next benchmark round) still waits for the
  blind labels (#97), and no new runs go into the unlabelled queue.

Owner 2026-12-31: record it here; draft questions on unclear rules for the owner to review
(nothing is posted on the challenge repo without the owner's OK on the text); plan an adapter
from T2S case files to gauge checks, plan only, no code. Effect on the plan: none until the owner approves that plan.

### 3.3 `earthtojake/text-to-cad` — the largest adjacent project

Facts: [research §3.3][a-s33].

> **Read this gap carefully.** It has no coded watertight check, volume/mass bounds,
> interference check or blocking printability gate. Pre-red-team, these absences were written
> up as *our wedge*.
> They are not. The red-team showed a pre-declared spec does not deliver broad correctness,
> and that the "independent spec" is fiction when one intelligence authors both spec and
> geometry. The absences are still real, and the cheap ones (watertight, volume band) are
> worth having — as a necessary-not-sufficient preflight, not as a claim to beat them.

The defect class one HN commenter reported (gussets over holes, holes that may not go through) is the
local, unforeseen class that no deterministic check catches, and the reason the render is the
primary gate.

**Adopt from it:**

- `selector_manifest_diff` — cheap deterministic regression check for unintended topology
  change between iterations. Directly reusable in `verify/regression.py` (M4).
- `assert_close` / `assert_bbox_coordinate` / `assert_bbox_span` — clean tolerance-assertion
  shape to mirror in `verify/preflight.py` (M2).
- "Edit source, never exported artifacts" — single-source-of-truth discipline; enforced here
  by `.gitignore`.
- Catalog-check-before-generate (`step.parts`) — do not model what you can buy.
- Their `benchmarks/*.md` format (prose prompt + explicit checklist with dims, counts,
  "exactly one watertight solid") is a good template for authoring regression specs.
- The reported failure modes are concrete target cases — for the *render*, not the preflight.

### 3.4 `jdilla1277/agentcad` — the closest on thesis

Facts: [research §3.4][a-s34]. It uses the backend this plan chose and already does the shape
of v0; its pre-mesh B-rep validity check is arguably stronger than mesh-level watertightness.

**What this means, stated plainly.** The technical wedge is gone — someone else is on the
same backend doing the same three moves, and doing them well. What is left is the framing
this project treats as load-bearing and they do not state at all. That is a real difference
in an instrument whose failure mode is false confidence, but it is a *thin* one, and it is
worth being honest that it is thin. It does not change v0: the plan is estate-first, the
consumers are real, and the plan 001 §3.1 red-team already concluded there is no moat here. It
does raise the cost of ever weakening the honesty rules — see §3.2.

**Adopt from it:** the pre-mesh `is_valid` / free-edge check when build123d is present (M2), and the A/B-against-last-
version viewer, which is a cheaper regression UX than the manifest diff planned for M4.

### 3.5 CAD MCP servers

Facts: [research §3.5][a-s35].

- Claude for Fusion, first-party and so the most significant CAD-MCP entry, does not change
  the verdict: it is generation-only like the rest. The Fusion MCP servers
  reinforce the Fusion 360 API "Hold" (§3.1, desktop-app dependent).
- Vendor and CAE agent tooling (Rank: adjacent (low), 2026-12-26): none of it describes an
  independent check of what the agent wrote, so the verdict stands. Gmsh and CalculiX
  ([`reference/cae.md`](reference/cae.md) §2) are the place to start if CAE is ever built.
- Claude for Manufacturing (Rank: adjacent (low), 2026-11-14): its checks are the same class as
  this repo's preflight, and it is *not* plan 001 §3.1's target case (a parameter sweep has no
  fixed acceptance contract). **Effect on the plan:** none. Relevant only if the owner has a
  Fusion model they would sweep and would review every variant's render.
- **Net effect on the standing verdict:** unchanged. No render+VLM output-verification analogue
  was found for Revit either — ArchiLabs is an open question, not a counter-example yet.

### 3.6 GUI automation state of the art (context for the deferred GUI leg)

Facts: [research §3.6][a-s36]. No mature, publicly documented screenshot-vision agent drives
FreeCAD, Fusion or SolidWorks GUIs; commercial CAD AI uses native API or macro hooks. This is
why the GUI leg, if ever built, would target *browser*-based CAD via DOM selectors, which
removes the pixel-guessing failure mode. **The GUI leg is deferred outright** — plan 001 §5.

### 3.7 BIM — three regimes; IFC adopted behind a data gate

Facts: [research §3.7][a-s37].

Raised 2026-09-10 as a scope question (broaden this project to BIM for "synergies").
**Verdict: BIM is not one verification problem, it is three, and they don't share this
project's shape.**

**Updated 2026-10-06, on the premise that a BIM user with real project data exists.** Regime 1
(clash): the conclusion that BIM "needs nothing from this project" was about a *render+VLM*
gate, and still holds — but deterministic clash detection is an open, headless tool (IfcClash),
so the gauge can report it as a **gate** cheaply. Regime 2 (BIM-driven fabrication): if such a
consumer existed, v0's architecture plausibly applies with no new backend; none exists, so it
is a landscape note, not a trigger. Regime 3 (compliance) **splits**: requirements already
encoded as IDS are a deterministic gate; interpreting legal text stays inform-only, because
gating "code-compliant" would be the CAE false-confidence failure. The plan carries this as a
data-gated milestone (plan 001 §13).

- **Tools:** the owner's bar is free tools only; IfcOpenShell is the free, headless route, and
  this project prefers the CLIs.
- **Independence caveat:** a track that authors with IfcOpenShell and is scored by the
  IfcOpenShell-based checker shares one library on both sides, so it needs an independent
  cross-check (ifc-lite is the strongest candidate). Not wired.
- **Licence:** ifcopenshell, ifcclash and ifctester are LGPLv3+, and ifctester hard-depends on
  `bcf-client` (GPLv3). Their compatibility with this repo's Apache-2.0 is an owner decision,
  not settled here; plan 001 §13.4 recommends keeping the GPLv3 package out of the dependency
  tree (§12 item 9).
- **Scans and splats:** a scan reference would be the laser or LiDAR point cloud with a stated
  tolerance, not a splat, else `SKIP`. If MB ever takes scans, copy the per-element form: a
  tolerance the user supplies (else `SKIP`), checked in both directions, and a "not observed"
  state that never passes. Owning a LoRA
  model is the opposite of this project's no-model design.
- **AutoCAD and Revit logs** (adjacent (low)): a log is advisory evidence and never a gate;
  gate on the artifact. Exit 0 without output is `FAIL`; a log that wasn't produced is `SKIP`,
  not `PASS`; parse loosely and never infer success from the absence of an error line; keep
  logs per run with a SHA-256 and the tool version. Effect none; MB would gain the
  export-log points if it activates.

Per-entry decisions (Lines: [BIM at e8c2104][g-bim]): Constor (183-191), Moving Atoms
(193-220), Gradon (222-226), scan-to-BIM services (243-258), the Bonsai MCP bridges and pages
(281-305), MutinyBIM (307-312), flinker ifc-mcp (314-316) and ArchLang (318-336, same shape as
this repo, not a consumer) are all Rank: adjacent (low) with no effect on the plan. S2Bench is
in the decision-bearing table above.

## 4. Upstream contribution stance

**Decided 2026-07-20: issue-first probe, commit no code yet.** Ask
`earthtojake/text-to-cad` what would actually help before writing anything. Rationale:
solo maintainer already carrying 12 open PRs, so unsolicited large PRs likely stall; their
answer informs scope; costs nothing. The upstream state itself is in [research §4][a-s4].

**Offerable today (exists, battle-tested):**

| Asset | Source | Their gap |
|---|---|---|
| Headless slicer printability gate | `../so101-biolab-automation/src/hardware/slicer/validate.py:1-275`, `../i3mega-pipettebot/tools/slicer/validate.py:77-132` | Their `gcode` skill has only a diagnostic `--dry-run`, explicitly not wired as a gate |
| ~20 real parametric parts with engineering constraints (payload budget, Z-envelope) | `../so101-biolab-automation/src/hardware/parts.json`, `../i3mega-pipettebot/tools/cad/parts.json` | Their `benchmarks/` are 10 synthetic prompts |
| Coordinate-frame inversion writeup (CAD `+Y` vs machine `+Y`) | `../i3mega-pipettebot/.claude/rules/cad-script-conventions.md`, `AGENT_LEARNINGS.md:7-18` | Relevant to their URDF/robotics output |

**Deliberately withheld: the benchmark grader.** Their `benchmarks/*.md` carry test-case
checklists with no grading script, and the author has publicly said benchmarks are in
progress. Reconsider only as a deliberate strategic choice, not as incidental goodwill.

**Not contributable:** the qte77 operating model, governance scaffolding, and `gha-*`
actions. Pushing estate governance into a third-party OSS project reads as self-promotion,
not help.

**License note:** estate repos are Apache-2.0; `text-to-cad` is MIT. Any contribution means
relicensing our own code to MIT. Permissible as copyright holder, but must be deliberate
and stated in the PR.

## 5. CAD vendors — what this means for this project

Facts: [vendor analysis][a-ven].

- **Nothing there replaces an independent check** of generated geometry. Most vendors put a
  human in the loop and stop there. Siemens (2026-12) comes closest, with an agent that runs
  rule checks inside its own licensed tool.
- **Fusion Compute MCP is actionable:** it could add a Fusion track to the benchmark, run
  from a Linux host or a Fly.io machine, scored by `caxgauge check` like the build123d and
  OpenSCAD tracks. Needs a Fusion licence; the beta caps concurrency. Not started — see plan
  001 §5 BENCH.
- **Everything else is information, not a dependency.**
- **Added 2026-12-26:** the BIM vendors ship agent routes into native models. The pages read
  show no check that is independent of the vendor's own tool, works on an exported file and
  needs no licence.

## 6. Benchmarks — where this repo stands (2026-11-14)

Facts: [benchmark landscape][a-bench]. The benchmark decisions themselves live in plan 001 §5
(BENCH-3 and its re-gating).

- **Met:**
  - bounds are declared in each brief before any run, and are two-sided
  - no model judges; the human labels blind (`bench/blind.py`)
  - a fresh scratch directory per run; pinned model; spend caps
  - each artifact is checked directly
  - control parts on all 18 bounded briefs, known-good parts for 3 of them
    (`tests/test_bench_controls.py`)
  - a fixed review rubric (`bench/rubric.md`)
  - every band recomputed from its closed form (`tests/test_bench_bands.py`)
  - per-run provenance (`bench/provenance.py`), from the next run on
- **Open:** construct and task validity (every brief states its dimensions), no held-out
  briefs, no second rater, no uncertainty reported, no datasheet. The 30 pilot runs have no
  provenance, and it can't be backfilled.
- **An independent review (Fable, 2026-11-13)** judged the benchmark the wrong priority while
  no labels exist. It also argued that the plan's own target case is a part regenerated
  against a stable contract (plan 001 §3.1 ICP), not one-shot briefs. Its sharpest point: blind
  labelling hides the design source, yet the real defects so far were found by reading it.
  Hence the rubric's `unsure`.

Per-entry readings (Lines: [benchmarking at e8c2104][g-bench]): the benchmark rule forbids an
LLM judge, so only run hygiene carries over from the cornerstone papers (32-34); there is no
reference model, the oracle is a closed-form bound plus a human (48-50); CADGenBench is the
closest relative and a candidate external task set if BENCH-3 needs one (52-67); the pilot's
three runs per brief and tool are too few to rank tools, which bears on BENCH-3's run count
(90-92); the checks-versus-passing papers
support §3.1 and a held-out set (111-115); the 2026 benchmarks are each adjacent (low), with
Parametric CAD Bench a candidate set and the perturbation and typed-requirement ideas recorded
only (119-156); our control parts test the checker on a smaller scale, and Workflow-CAD's code (PolyForm
Noncommercial) and data (CC BY-NC 4.0) can't be reused here (158-163); ArchLang's
practices are things we don't yet do, recorded only (185-222). Effect on the plan: none.

**CADGenBench, re-read at source 2026-12-31** ([README at `33304cf`][cgb]; owner 2026-12-31:
add it here). It is the closest open counterpart to nasa/T2S (§3.2) found in a search for
similar challenges. Entrants send one STEP/BREP per sample, from any tool, and the organisers'
leaderboard Space scores it server-side against ground truth it keeps private. A validity gate
(a well-formed, watertight BREP) comes first and zeroes every other score on failure. Then
come shape similarity, mating features checked against authored keep-in and keep-out
sub-volumes, and topology (Betti numbers). Rows publish unvalidated until a maintainer promotes
them. The code is Apache-2.0; the data licence was not read at source. Rank: adjacent
(medium). What bears on this project:

- **Same kind of check as plan 010.** Validity first, then keep-out overlap, is the order the
  T2S adapter plan proposes (plan 010, proposed). One facts layer could serve both, but
  nothing is planned for CADGenBench until plan 010 is approved.
- **Similarity is not a requirement.** Most of its score measures closeness to a hidden
  reference part; this gauge checks declared bounds. Only the validity and keep-in/keep-out
  ideas carry over.
- **Its baseline loops until valid.** The reference generator rewrites its CAD code until the
  artifact validates. That is generation, not checking; this gauge still runs no
  auto-critique loop (`.claude/rules/verification-honesty.md`).

Effect on the plan: none. It stays the candidate external task set named above if BENCH-3
needs one, and BENCH-3 still waits for the blind labels (#97).

## 7. Engineering-AI map — scope

Facts: [map][a-map]; its category table gives the reason each group is outside geometry
checking. This project checks AI-generated **engineering geometry** — CAD, with BIM
and CAE as adjacent areas — so most of the map is context, not scope. Being out of scope is a
statement about this project's scope, not about the company. Closest to scope, worth individual
triage if the scope widens: battery simulation, simulation computing, driving simulation,
SysML/MBSE, PLM/QMS, browser-based machine design and product configuration vendors (listed by
name in the map). The proposed deletions were withdrawn (plan 001); the map stays a dated
record, now in the research copy.

## Provenance

On 2026-12-27 the CAx research moved from this repo to ai-agents-research (its PR
[#1663][airespr], merge commit `df6cbcd`).

| Former file here (now a pointer) | Research copy in ai-agents-research |
|---|---|
| `reference/landscape.md` | [`cax-landscape.md`][a-hub] |
| `reference/landscape-adjacent.md` | [`cax-adjacent-landscape.md`][a-adj] |
| `reference/landscape-bim.md` | [`bim-landscape.md`][a-bim] |
| `reference/vendor-ai.md` | [`cad-vendor-ai-analysis.md`][a-ven] |
| `reference/engineering-ai-map.md` | [`engineering-ai-map-landscape.md`][a-map] |
| `reference/benchmarking.md` | [`cad-benchmarking-landscape.md`][a-bench] |

The full text as it stood here before the move is kept at commit `e8c2104`:
[landscape][g-hub], [adjacent][g-adj], [BIM][g-bim], [vendors][g-ven], [map][g-map],
[benchmarking][g-bench]. The "Lines" column and notes in §3 and §6 cite those files.
[`reference/landscape-videos.md`](reference/landscape-videos.md)
(§3.8), [`reference/cae.md`](reference/cae.md) and
[`reference/rendering-libraries.md`](reference/rendering-libraries.md) stay in this repo.

[aires]: https://github.com/qte77/ai-agents-research/tree/main/docs/non-cc/cax
[airespr]: https://github.com/qte77/ai-agents-research/pull/1663
[a-hub]: https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/cax-landscape.md
[a-adj]: https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/cax-adjacent-landscape.md
[a-bim]: https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/bim-landscape.md
[a-ven]: https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/cad-vendor-ai-analysis.md
[a-map]: https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/engineering-ai-map-landscape.md
[a-bench]: https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/cad-benchmarking-landscape.md
[a-s1]: https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/cax-landscape.md#1-why-vlm-spatial-judgment-cannot-be-trusted
[a-s2]: https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/cax-landscape.md#2-mitigations--what-works-and-what-does-not
[a-s31]: https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/cax-landscape.md#31-backends
[a-s32]: https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/cax-adjacent-landscape.md#32-adjacent-projects
[a-s33]: https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/cax-landscape.md#33-earthtojaketext-to-cad--the-largest-adjacent-project
[a-s34]: https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/cax-landscape.md#34-jdilla1277agentcad--deterministic-checks-plus-renders
[a-s35]: https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/cax-landscape.md#35-cad-mcp-servers
[a-s36]: https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/cax-landscape.md#36-gui-automation-state-of-the-art
[a-s37]: https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/bim-landscape.md#37-bim--three-regimes-ifc-behind-a-data-gate
[a-s4]: https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/cax-landscape.md#4-upstream-state-of-text-to-cad
[g-hub]: https://github.com/qte77/agentic-cax-gauge/blob/e8c210460d3bd3d54335815ade05d425d3c834a3/docs/reference/landscape.md
[g-adj]: https://github.com/qte77/agentic-cax-gauge/blob/e8c210460d3bd3d54335815ade05d425d3c834a3/docs/reference/landscape-adjacent.md
[g-bim]: https://github.com/qte77/agentic-cax-gauge/blob/e8c210460d3bd3d54335815ade05d425d3c834a3/docs/reference/landscape-bim.md
[g-ven]: https://github.com/qte77/agentic-cax-gauge/blob/e8c210460d3bd3d54335815ade05d425d3c834a3/docs/reference/vendor-ai.md
[g-map]: https://github.com/qte77/agentic-cax-gauge/blob/e8c210460d3bd3d54335815ade05d425d3c834a3/docs/reference/engineering-ai-map.md
[g-bench]: https://github.com/qte77/agentic-cax-gauge/blob/e8c210460d3bd3d54335815ade05d425d3c834a3/docs/reference/benchmarking.md
[s38]: reference/landscape-videos.md#38-videos-transcripts-and-model-repositories--researched-2026-11-22
[t2s]: https://github.com/nasa/T2S/tree/ada84a97e5e713d8f86a57f9b7f81f3a26a92f6e
[t2s-ch]: https://github.com/nasa/T2S/blob/ada84a97e5e713d8f86a57f9b7f81f3a26a92f6e/challenges/text-to-structure/README.md
[t2s-readme]: https://github.com/nasa/T2S/blob/ada84a97e5e713d8f86a57f9b7f81f3a26a92f6e/README.md
[cgb]: https://github.com/huggingface/cadgenbench/blob/33304cf771fc5639144b1df9611e347251052cf8/README.md
