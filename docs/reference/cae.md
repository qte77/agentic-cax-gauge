---
title: CAE outlook — feasibility, trust boundary, and why the seam stays empty
purpose: The owed CAE research, so the deferred verify/sim.py seam rests on evidence rather than assumption
created: 2026-07-25
updated: 2026-12-26
validated_links: 2026-12-26
status: reference — research complete, no CAE work authorised
---

This is the research the plan owed (`001-v0.md` §12.1). It had failed twice — once off-task,
once on a rate limit — and the standing rule was that writing it from memory would put
unsourced claims in the corpus. Every claim below carries its source; claims that could not
be verified are labelled, not smoothed over.

**Read this before touching `verify/sim.py`.** Its headline finding contradicts the reason
the seam was reserved.

## 1. The verdict: the plan's hypothesis was wrong

Plan §4 reserved `verify/sim.py` on this reasoning:

> a CAE acceptance check ("peak stress under yield") is structurally identical to a geometry
> check ("bbox under 80mm") — a bound on a measured scalar.

**That is false, and the difference is exactly the one this project exists to respect.**

A bbox check measures the artifact directly: the mesh *is* the thing being measured, so
"passes" and "is within envelope" are the same statement modulo export bugs. A stress check
measures a scalar at the end of a chain of independent human judgements — mesh density,
boundary conditions matching the real load case, unit consistency across the input deck,
solver convergence, and material/turbulence model choice. **Any one of them can be wrong
while the solver exits 0 and returns a plausible number.**

This is not a hedge; it is why formal V&V standards exist. ASME V&V 20-2009 requires a
documented grid-convergence study across at least three mesh densities before a CFD or
heat-transfer result may be called validated ([V&V 20][vv20]), and the Method of
Manufactured Solutions exists because "the solver ran" does not establish that the
discretisation is even correct for the equation class ([MMS][mms]).

**So CAE sits on the render side of this project's trust boundary, not the preflight side.**
A geometry preflight is cheap, deterministic and trustworthy for what it covers. A CAE
result needs a human to judge whether the *setup* was valid before its number means
anything. Same relationship the render has to the human: it informs a decision, it does not
make one.

A CAE check can still be *reproducible* — same inputs, same number, that is just numerics —
and there are honest CAE-shaped checks that fit this project's stance: "did residuals
converge", "did the grid-convergence index stay under X%". Those are necessary-not-
sufficient checks about *the simulation*, not claims about the part. What does not fit is
`peak_stress < yield` as a pass/fail gate. That is the §3.1 false-confidence failure with
extra steps, and it would be the most dangerous instance of it in the project, because a
stress number carries far more unearned authority than a bounding box.

**Consequence for the seam:** keep `verify/sim.py` reserved — it still costs nothing — but
the rationale in plan §4 is corrected, and anything built there reports into the human
review artifact, never into the pass/fail verdict.

**Corroboration from an unrelated domain, 2026-09-10.** Investigating BIM as a scope
question ([BIM research](https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/bim-landscape.md) §3.7) surfaced the same pattern outside CAE
entirely: structural footing/foundation design (base-pressure, stability, strength-design
checks) looks bbox-shaped at first glance — a computed scalar compared against an allowable
limit — but base pressure is compared against *allowable soil bearing pressure*, which
depends on a geotechnical report's assumptions, the chosen load case, and a safety factor.
Same chain-of-judgement problem as `peak_stress < yield`, in a completely different
engineering discipline. Treat this section's verdict as a general principle — "a bound on a
directly-measured artifact" vs. "a bound on a scalar at the end of assumptions" — not a
CAE-specific one.

## 2. Solver feasibility — which are CI-viable

The good news: headless, licence-free CAE in CI is genuinely practical. Six of eight run on
a stock GitHub Actions Linux runner with no licence gate.

| Solver | Licence | Headless from Python | Install weight | CI-viable |
|---|---|---|---|---|
| [Gmsh][gmsh] | GPL-2.0+ w/ linking exception | Official API, `pip install gmsh` | ~36-42 MB wheel | **Yes — easiest by far** |
| [CalculiX][calculix] | GPL-2.0+ | `ccx` is a headless CLI; [`pycalculix`][pycalculix] adds model building | conda-forge, tens of MB | **Yes** (skip the CGX GUI) |
| [FEniCSx][fenicsx] | LGPL-3.0+ (Basix MIT) | Pure Python API, no GUI at all | conda-forge + PETSc/MPI | **Yes** — its own CI uses GH Actions |
| [OpenFOAM][openfoam] | GPL-3.0 | [`foamlib`][foamlib] (modern) or PyFoam (legacy) | Docker `-run` ~300 MB | **Yes** — upstream runs GH Actions |
| [SU2][su2] | LGPL-2.1 | Official `pysu2` SWIG wrapper | meson/ninja source build | **Yes**, with a build step |
| [Elmer][elmer] | LGPL-2.0 core, GPL-2.0 GUI/modules | [`pyelmer`][pyelmer] wraps solver + grid | Source build, standard toolchain | **Yes**, with a build step |
| [code_aster][codeaster] | GPL-3.0 / CECILL-C / Apache-2.0 / LGPL-3.0 | Python module since v15.4, but the practical path is the GUI-oriented Salome-Meca bundle | conda-forge exists; heavy | **Marginal** — no lightweight recipe found |
| [PyMAPDL][pymapdl] | Wrapper MIT; **MAPDL proprietary** | Yes, gRPC | Large container **plus a licence server** | **No** — [Ansys Student terms][ansysterms] do not permit this |

Note the licence split on Elmer (LGPL core, GPL GUI) — only the core matters headlessly.
PyMAPDL is the single hard stop: the wrapper being MIT is irrelevant when the solver needs a
paid licence.

**If CAE is ever built, start with Gmsh + CalculiX.** Smallest install, no build step, no
licence, and together they cover mesh generation plus linear-elastic FEA — which is the only
regime the literature below shows agents handling with any consistency.

**Added 2026-12-26: releases read at each project's repository.**

- [FEniCSx][dolfinxrel] v0.12.0 (2026-12-11).
- [SU2][su2rel] v8.6.0 (2026-10-30).
- [Elmer][elmerrel] 26.2.1 (2026-04-29).
- [PyMAPDL][pymapdlrel] v0.74.1 (2026-08-17).
- [foamlib][foamlibrel] v1.10.7 (2026-12-01).
- [pyelmer][pyelmerrel] v1.2.1 (2024-02-16), with no release since.
- [pycalculix][pycalculixrepo] is archived, and its README says it is no longer maintained.
  Don't pick it up for the CalculiX route in the table above.

Read at each project's own site on 2026-12-26:

- [Gmsh][gmshrel] 5.0.0 (2026-12-18), a new major version. Its changelog makes a new parallel
  3D Delaunay mesher the default and lists incompatible changes, to the API among them.
- [CalculiX][ccxhome] 2.24. The home page announces it without a date.
- [OpenFOAM][oforgdl] 14 from the OpenFOAM Foundation (2026-07-14, patch releases since).
- [OpenFOAM][ofcomnews] v2606 from Keysight OpenCFD (2026-06-26).
- [code_aster][astertags]: on the project's GitLab tags page, the `stable` tag sits on 17.6.0
  and the `testing` tag on 18.2.0; the newest tag is 18.2.2. The dates shown there are commit
  dates: 2026-12-11, 2026-12-09 and 2026-12-24. No release was read on the project website.

## 3. LLM-driven CAE — what the reliability numbers actually say

Capability is real and improving. Reliability is the problem, and the two papers that
specifically measured it found the same failure shape this project was built around.

**The linchpin finding** ([arXiv:2408.13406][fea], verified directly — 1,120 controlled
trials, 7 role configurations × 4 tasks, AutoGen, linear-elastic FEA):

- The rebuttal/critic agent **endorsed rather than challenged outputs, agreeing 85-92% of
  the time, including on errors.**
- A **"verification-validation gap where executable but physically incorrect code passed
  undetected."**
- **"No agent combination successfully validated constitutive relations in complex tasks."**
- Adding reviewer agents *reduced* success via premature consensus; the best configuration
  was a minimal three-agent team.

Read that against plan §3.1. The red-team killed the bounded auto-critique loop on
first-principles reasoning about Goodhart selection. This is independent empirical
confirmation from a different domain: **LLM critics endorse rather than catch.** It is the
strongest external evidence the project has for its own core design decision, and it belongs
in the argument.

Reported capability, for calibration — note every benchmark is small:

| System | Result | Benchmark size | Source |
|---|---|---|---|
| MetaOpenFOAM | 85% pass rate | **8 tasks** | [arXiv:2407.21320][metafoam] (verified) |
| Foam-Agent 2.0 | 88.2% (vs 55.5% for MetaOpenFOAM on the same set) | 110 tasks | [arXiv:2509.18178][foamagent] |
| CAX-Agent | 92.7% completion, 84% zero-intervention | 50 tasks, explicitly "structurally simple geometries" — no nonlinear materials, no assemblies, no multiphysics | [arXiv:2605.15218][caxagent] |
| ALL-FEM | 71.8% correct code | 39 problems | [arXiv:2603.21011][allfem] |
| OpenFOAMGPT | **No quantitative benchmark** — qualitative case studies only. Authors state "human oversight remains crucial" | — | [arXiv:2501.06327][ofgpt] |

**Pattern:** 8-110 task benchmarks, 55-93% success depending on how simple the tasks are and
how many self-correction turns are allowed, and *not one* claims unsupervised production
reliability. Several explicitly disclaim it. Treat any future "agentic CAE" claim against
this baseline.

**Added 2026-12-18: a vendor's own case of a better part making a worse car.** [OpenAI's post
on Mazda][mazda] (2026-12-09, read at source; simulation results reported by the vendor) has an
agent reshaping a front panel and simulating each version in OpenFOAM. One version had a 12.8%
lower local pressure deficit than the production part. Mazda's whole-car run in STAR-CCM+ then
showed total drag going up. The local number improved, and only a check at a wider scope, in a
different solver run by the customer, showed that the car got worse.
The page mentions no wind tunnel or crash test and no acceptance step for the agent's designs.

**Surrogates, same date, vendor claims.** OpenAI reports 0.95% average drag error on DrivAerML
with 400 training cars. [Mistral's crash model][mistralcrash], trained on about 40,000 vehicle
crash runs, reports about 0.7% error on one occupant-load measure and 5.65% on peak
deceleration, for full-frontal crashes only. Mistral says conventional simulation, testing and
engineering sign-off stay the basis for certification. Its [paper][mistralcrashpaper], read in
part, compares predictions with solver output; we found no comparison with a physical crash
test there, nor the two error figures above. Both fit §1: a surrogate informs, it never gates.

## 4. Guardrails practitioners actually use

Named, citable practice — useful if honest CAE-shaped checks are ever built:

- **Grid Convergence Index / Richardson extrapolation** — coarse/medium/fine triplet,
  residuals dropped ≥3 orders of magnitude, prism-layer settings held constant across grids
  ([GCI][gci]).
- **ASME V&V 20-2009** — the standard requiring the above before calling a result validated
  ([V&V 20][vv20]).
- **Method of Manufactured Solutions** — solve a modified PDE with a known exact solution,
  confirm the theoretical order of accuracy under refinement; catches solver bugs
  independent of the application case ([MMS][mms]).
- **ERCOFTAC Best Practice Guidelines** — industry-consensus coverage of numerical error,
  turbulence-model choice, user error, and required sensitivity tests ([ERCOFTAC][ercoftac]).

**Gap, stated rather than filled:** no named, citable methodology was found for
unit-consistency checking or boundary-condition auditing — only generic advice. If CAE is
built, that is an unsolved area, not an oversight in this sweep.

## 5. Agent-facing simulation tooling

Thin and immature in mid-2026, and still no dependency candidate. By December 2026 there are
more servers, including some for open solvers; the vendor servers still need their licensed
products. Entries added 2026-12-26 are Rank: adjacent (low),
and describe what each project says about itself. None was run here.

| Project | State |
|---|---|
| [FEA-MCP][feamcp] | MIT, Windows-only, ETABS/LUSAS. Its own roadmap admits materials, loads, BCs and analysis execution are missing — geometry only. Superseded (read 2026-12-26): its README points to [LUSAS-MCP-Server][lusasmcp], a proprietary-licence server from the LUSAS vendor that needs a LUSAS licence (v1.0.2, last commit 2026-11-27) |
| [openfoam-mcp-server][ofmcp] | ~75% operational by its own notes; OpenFOAM 12 integration incomplete; framed as education, not production. Apache-2.0, last commit 2026-01-18 |
| [CFD-copilot][cfdcopilot] | Peer-reviewed; MCP used to separate LLM reasoning from tool execution |
| Marketplace "CFD/FEA skills" (mcpmarket, SkillsMP, skills.rest) | **UNVERIFIED** whether these execute a solver or are prompt scaffolding — a fetch was rate-limited before confirmation |
| [PyAnsys MCP servers][pyfluentmcp] (read 2026-12-18) | Apache-2.0, from Ansys: nine product servers (Fluent, Mechanical, AEDT, MAPDL, CFX and others) on a shared base. Only PyFluent's README was read: 20 tools, solver changes only through validated tools, Python only in a sandbox, and a mesh-quality tool. Live sessions need a licensed Fluent. The shared base, [pyansys-common-mcp][ansyscommon], was at v0.4.0 (2026-12-22, read 2026-12-26) |
| [MATLAB MCP server][matlabmcp] (v0.18.0, 2026-12-23) | From MathWorks: runs code and test files, static code analysis. The licence allows use only with MathWorks products, so this project can't adopt it |
| [Simcenter STAR-CCM+ 2612][starccm] (vendor blog, 2026-12-02, read 2026-12-26) | Siemens says it has native MCP servers through which agents summarise and edit a simulation setup. Commercial solver |
| [SimScale MCP server][simscalemcp] (read 2026-12-26) | Hosted, commercial: CAD preparation, meshing, solving and results. The page says every plan has it, and also invites readers to ask about enterprise access |
| [COMSOL MCP Server][comsolmcp] (announced 2026-09-16, read 2026-12-26) | New in version 2027: geometry to results through the COMSOL API, with a [setup guide][comsolsetup]. Announced [on 2026-09-16][comsolpr]; the [download page][comsoldl] lists version 2027.0 dated 2026-12-16. Commercial solver |
| [openPASO][openpaso], formerly OASiS (read 2026-12-26) | MIT. One MCP server, 28 tools, nine solvers including FEniCSx, NGSolve, Kratos and deal.II. v1.4.0, last commit 2026-12-09. Its "checks the answer" is the project's claim |
| [openfoam-mcp][ofmcp32] (read 2026-12-26) | MIT, 32 tools: cases, meshing, runs, convergence reading, renders. Its README says it is not a sandbox. v0.3.0, last commit 2026-12-24 |
| [Foam-Agent][foamagentrepo] (read 2026-12-26) | MIT. The §3 system now lists MCP tools. v3.0.0, last commit 2026-12-25 |
| [CAE-Agent-Hub, CalculiX server][ccxhub] (read 2026-12-26) | MIT. Parses and edits `.inp` decks, runs `ccx`, reads results, sizes shell and beam models. It notes that `ccx` can exit 0 after printing an error. Last commit to this server 2026-08-22 |
| [calculix-mcp-rs][ccxrs] (read 2026-12-26) | AGPL-3.0, 20 tools: deck editing, mesh checks, solver jobs, convergence diagnosis, result queries. Last commit 2026-12-19 |

**Added 2026-12-26: a pass/fail answer is already on offer.** [CAD/CAE Copilot][cadcae] (MIT,
build123d and CalculiX over MCP, v0.1.0-alpha.6) shows an example that asks the agent which
of two loads passes a deflection limit. By §1, that answer informs a human who has checked the
setup. It is not a gate.

**Added 2026-12-26: papers on agents and runs that finish but are wrong** (abstracts only, Rank:
adjacent (low)):

- [MooseBench][moosebench] (220 multiphysics cases): 41-60% of the runnable MOOSE inputs from
  three models differed from the expert reference. The authors check the encoded equations
  from the input file, without a solver run or an LLM judge.
- [A graphene-growth case study in MOOSE][falsesummit]: staged prompting with literature guidance gave
  converged, plausible-looking runs with wrong physics; in one of them the model defended the
  result as valid.
- [GeoFEM-Bench][geofem] (54 geotechnical tasks, some referenced to field measurements): one
  agent scored 0.79 overall in a single run on one FEM program: 0.97 on the 44 tasks it
  answered, while 10 ran out of time. The field cases, which leave engineering judgement to
  the agent, scored 0.56.
- [MOOSEnger][moosenger] (Idaho National Laboratory, a MOOSE assistant): the authors report
  90% success with their agent harness around GPT-5.2 and 5% for the model alone, over
  categories of 25 cases each. The abstract does not say what counts as success.

Method note, consistent with [research §3.0](https://github.com/qte77/ai-agents-research/blob/main/docs/non-cc/cax/cax-landscape.md#30-sweep-coverage--what-was-searched-and-what-was-not): marketplace listings
surfaced FEA/CFD tools that arXiv and GitHub searches did not. Search them every time.

## 6. Topology optimisation and DoE

Active 2026 arXiv cluster, all proof-of-concept: [TO-Master][tomaster] (LLM agent over
JAX-FEM sensitivity analysis), [TopOptAgents][topopt] (six-agent self-refinement), and
[LLM-as-SIMP-controller][simp]. **No benchmark sizes or success rates were surfaced for any
of the three** — abstracts only. Nothing here is decision-relevant yet.

**Added 2026-09-10 — [PhysicsBench][physicsbench].** A new (Aug 2026) unified benchmark/live
leaderboard ranking 66 generative and predictive models (diffusion/GAN/VAE vs. neural
operators/transformers) on industrial CAD/CFD/FEA tasks — structural, aero, acoustic,
porous-flow, modal. Same bucket as the cluster above: worth tracking as the closest thing to
a manufacturability/physical-validity benchmark that exists, but it's a model-ranking
leaderboard, not a CI-viable tool, and doesn't change §2's reliability verdict.

## 7. Unverified — do not cite these as settled

- **FoamGPT**, resolved in part 2026-12-26: the [repo][foamgpt] reports 47.5% for its best
  adapter on 33 held-out cases (new parameter values of its 11 training case families), where
  success means the solver finishes with finite fields within ten attempts.
  Its workshop paper covers an earlier study and was not read.
- **PDE-Agents**, corrected 2026-12-26: the [paper's][pdeagents] abstract reports 85.4%
  first-try and 97.8% overall success over 1,369 runs. The ~60% one-shot figure this list
  carried from a secondary summary is not in the abstract.
- **code_aster / Salome-Meca** container size — no figure found.
- Whether **marketplace CFD/FEA skills** run a solver or only scaffold prompts — fetch
  rate-limited.
- **TO-Master / TopOptAgents / SIMP-controller** benchmark sizes and success rates.

[mazda]: https://openai.com/index/mazda-openai-automotive-design-astra/
[mistralcrash]: https://mistral.ai/news/mistral-crash-dynamics/
[mistralcrashpaper]: https://arxiv.org/abs/2612.04257
[pyfluentmcp]: https://github.com/ansys/pyfluent-mcp
[dolfinxrel]: https://github.com/FEniCS/dolfinx/releases
[su2rel]: https://github.com/su2code/SU2/releases
[elmerrel]: https://github.com/ElmerCSC/elmerfem/releases
[pymapdlrel]: https://github.com/ansys/pymapdl/releases
[foamlibrel]: https://github.com/gerlero/foamlib/releases
[pyelmerrel]: https://github.com/nemocrys/pyelmer/releases
[pycalculixrepo]: https://github.com/spacether/pycalculix
[gmshrel]: https://gmsh.info/CHANGELOG.txt
[ccxhome]: http://www.dhondt.de/
[oforgdl]: https://openfoam.org/download/
[ofcomnews]: https://www.openfoam.com/news/main-news
[astertags]: https://gitlab.com/codeaster/src/-/tags
[lusasmcp]: https://github.com/LUSAS-Software/LUSAS-MCP-Server
[openpaso]: https://github.com/open-PASO/openPASO
[ofmcp32]: https://github.com/0xFFD/openfoam-mcp
[foamagentrepo]: https://github.com/csml-rpi/Foam-Agent
[ccxhub]: https://github.com/Cai-aa/CAE-Agent-Hub/tree/main/MCP/CalculiX
[ccxrs]: https://github.com/carlomontec/calculix-mcp-rs
[cadcae]: https://github.com/armpro24-blip/cad-cae-copilot
[moosebench]: https://arxiv.org/abs/2605.09360
[falsesummit]: https://arxiv.org/abs/2606.21841
[geofem]: https://arxiv.org/abs/2612.09252
[pdeagents]: https://arxiv.org/abs/2606.07850
[ansyscommon]: https://github.com/ansys/pyansys-common-mcp
[starccm]: https://blogs.sw.siemens.com/simcenter/whats-new-simcenter-star-ccm-2612/
[simscalemcp]: https://www.simscale.com/technology/mcp/
[comsolmcp]: https://www.comsol.com/release/v2027
[comsolsetup]: https://www.comsol.com/support/learning-center/article/setting-up-the-comsol-mcp-server-to-integrate-ai-agents-168382
[comsolpr]: https://www.comsol.com/press-release/system-level-modeling-and-agentic-ai-take-the-spotlight-in-comsol-multiphysics-version-2027-14722
[comsoldl]: https://www.comsol.com/product-download
[moosenger]: https://arxiv.org/abs/2608.15881
[matlabmcp]: https://github.com/matlab/matlab-mcp-server
[vv20]: https://www.osti.gov/servlets/purl/1368927
[mms]: https://inis.iaea.org/records/2z3a8-jfr18
[gci]: https://cfd.university/blog/how-to-manage-uncertainty-in-cfd-the-grid-convergence-index/
[ercoftac]: https://www.ercoftac.org/publications/ercoftac_best_practice_guidelines/
[gmsh]: https://pypi.org/project/gmsh/
[calculix]: https://www.calculix.de/
[pycalculix]: https://pypi.org/project/pycalculix/
[fenicsx]: https://github.com/FEniCS/dolfinx
[openfoam]: https://openfoam.org/licence/
[foamlib]: https://github.com/gerlero/foamlib
[su2]: https://su2code.github.io/docs/Python-Wrapper-Build/
[elmer]: https://github.com/ElmerCSC/elmerfem/blob/devel/license_texts/ElmerLicensePolicy.md
[pyelmer]: https://github.com/nemocrys/pyelmer
[codeaster]: https://github.com/conda-forge/code-aster-feedstock
[pymapdl]: https://github.com/ansys/pymapdl
[ansysterms]: https://www.ansys.com/academic/terms-and-conditions
[fea]: https://arxiv.org/abs/2408.13406
[metafoam]: https://arxiv.org/abs/2407.21320
[foamagent]: https://arxiv.org/pdf/2509.18178
[caxagent]: https://arxiv.org/html/2605.15218
[allfem]: https://arxiv.org/abs/2603.21011
[ofgpt]: https://arxiv.org/abs/2501.06327
[foamgpt]: https://github.com/csml-rpi/FoamGPT
[feamcp]: https://github.com/GreatApo/FEA-MCP
[ofmcp]: https://github.com/webworn/openfoam-mcp-server
[cfdcopilot]: https://arxiv.org/html/2512.07917v1
[tomaster]: https://arxiv.org/pdf/2607.01812
[topopt]: https://arxiv.org/abs/2605.23273
[simp]: https://arxiv.org/html/2603.25099
[physicsbench]: https://arxiv.org/html/2608.24056
