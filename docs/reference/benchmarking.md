---
title: Benchmark practice — what the literature and RDI ask of a benchmark, and where ours stands
purpose: Evidence behind plan §5 BENCH-3 and the 2026-11-13 re-gating of the benchmark rows; not needed to build
created: 2026-11-13
updated: 2026-12-26
validated_links: 2026-12-26
status: reference
---

# Benchmark practice

What published work and the AgentBeats organisers (Berkeley RDI) say a good benchmark needs,
compared with this repo's `bench/`. The decisions this informs live in
[`plans/001-v0.md`](../plans/001-v0.md) §5 (rows BENCH, BENCH-2, BENCH-BIM, BENCH-3), not
here. Everything below was read at its source unless marked "abstract only". Summaries are
in this project's own words. Quotes are short and marked.

## 1. Cornerstones

| # | Principle | Source |
|---|---|---|
| 1 | **Task validity:** a task is solvable "if and only if the agent possesses the target capability" | [ABC, arXiv 2507.02825](https://arxiv.org/abs/2507.02825) |
| 2 | **Outcome validity:** the check's verdict "truly indicates task success". In ABC's audit of ten agentic benchmarks, seven had flaws here, seven had task-validity flaws, and all had gaps in how they reported results | ABC |
| 3 | **Trivial baseline:** in ABC's audit, an agent returning empty answers scored 38% on one benchmark. A score means little without a measured floor | ABC |
| 4 | **Construct validity:** the score must be evidence for the claim made. Of 445 LLM benchmarks reviewed, 21.7% leave the measured phenomenon undefined | ["Measuring what Matters", arXiv 2511.04703](https://arxiv.org/abs/2511.04703) |
| 5 | **Statistics:** only 16% of those 445 report uncertainty or a statistical test | "Measuring what Matters"; [BetterBench, arXiv 2411.12990](https://arxiv.org/abs/2411.12990) (46 criteria across design, implementation, documentation and maintenance) |
| 6 | **Contamination:** score only on items a model can't have trained on, e.g. items released after its cutoff | [LiveCodeBench, arXiv 2403.07974](https://arxiv.org/abs/2403.07974); [LiveBench, arXiv 2406.19314](https://arxiv.org/abs/2406.19314) (abstract only) |
| 7 | **Coverage stated honestly:** pick a feasible subset and name what is missing | [HELM, arXiv 2211.09110](https://arxiv.org/abs/2211.09110) (abstract only) |
| 8 | **Run hygiene:** each run starts from a fresh state and is isolated; one config fully describes a run; the benchmark is a lightweight verifier that checks the participant's artifact itself; baseline participants ship with it; participants "may be tested on held-out tasks" | Berkeley RDI: [AgentBeats tutorial README, tag v1](https://github.com/RDI-Foundation/agentbeats-tutorial/tree/v1), [competition page](https://rdi.berkeley.edu/agentx-agentbeats.html) |
| 9 | **Documentation:** a datasheet stating motivation, composition, collection and intended use | [Datasheets for Datasets, arXiv 1803.09010](https://arxiv.org/abs/1803.09010) (abstract only) |

RDI publishes no rubric for judging benchmarks. Its example benchmark judges a debate with an
LLM, which this project's rule forbids (`.claude/rules/verification-honesty.md`), so only its
run-hygiene principles carry over.

## 2. CAD benchmarks

| Benchmark | Reference answers | Scoring |
|---|---|---|
| [Text2CAD, arXiv 2409.17106](https://arxiv.org/abs/2409.17106) | DeepCAD models with prompts written by a vision model and an LLM from renders; no human annotation | F1 on primitives, Chamfer distance, invalidity ratio, GPT-4V pairwise, a user study |
| [CAD-Recode, arXiv 2412.14042](https://arxiv.org/abs/2412.14042) | 1M procedurally generated sequences, checked for validity by a geometry kernel | Chamfer distance, IoU, invalidity ratio |
| [CADPrompt, arXiv 2410.05340](https://arxiv.org/abs/2410.05340) | 200 references hand-written by one CAD expert, checked against the target in Blender, mismatches returned to the expert | Point-cloud distance, compile rate; its authors call distance metrics "noisy" |
| [CADTests, arXiv 2605.07807](https://arxiv.org/abs/2605.07807) (abstract only) | — | Executable tests of the prompt's geometric and topological requirements |
| [CADGenBench](https://github.com/huggingface/cadgenbench) (Hugging Face, Apache-2.0 code; read 2026-12-18) | Held privately; only the leaderboard reads them | Validity gate, then surface-distance F1 and volume IoU, interface match and topology (Betti numbers) |
| [Workflow-CAD, arXiv 2611.38444](https://arxiv.org/abs/2611.38444) ([repo][wfcad]; read in part 2026-12-18) | 200 tasks for an agent driving SolidWorks: text to part, three views to part, assembly | Geometry checks on the delivered STEP file with OpenCASCADE |
| [cad-agent][gyam] (TheGyam, MIT; README read 2026-12-18) | 30 part specs, each with a hand-written reference | One valid solid, bounding box, volume, every hole, minimum wall, then a boolean difference against the reference |

Most CAD benchmarks score shape distance against one reference. This project has no reference
model. Its oracle is a closed-form bound plus a human looking at the render, which is closer
to CADTests' requirement checks.

**Added 2026-12-18: CADGenBench is the closest published relative of this gauge's checks.** It
covers two tasks, drawing to part and edit a STEP file, and takes one STEP file per sample from
any tool. Two of its choices match ours, reached independently:

- **[Validity][cgb-valid] is a gate, not a score.** A part that isn't a well-formed, watertight
  solid scores zero whatever else it gets right. Sliver faces and loose tolerances are flagged
  and never gate.
- **[Interfaces][cgb-iface] are checked from both sides.** Regions that must be empty (a bolt
  hole) or solid (a boss) are compared together with a thin shell of the opposite material, so
  oversize and undersize both lose points. That is this repo's two-sided window rule. A group of
  mating features scores as its worst feature.

The difference is the oracle: it compares with a hidden reference part, and this project has
none. Rows publish as unvalidated until a maintainer reviews the method. Not checked: the
dataset's licence and its sample count. **Effect on the plan:** none now. It is a candidate
external task set for `bench/` if BENCH-3 ever needs one.

Mistral and NVIDIA [say][mistral-nv] they will build benchmarks for agents on CAE and EDA work.
Read 2026-12-18: announced only, with no release date or licence.

**Added 2026-12-18: three results on agents that pass most checks and still fail.** All
figures are the authors' own; nothing was re-run here.

- **[Physical-Engineering's Last Exam][ple]** (PLE; Google with Mercor, 85 tasks, [code][plerepo]
  Apache-2.0). 41 tasks have fixed executable graders; in most, hard constraints gate the
  quality part of the score. For the best setup on those tasks, a submitted item met 91% of
  its constraints on average, but only 41.3% of items met every hard one. The other 44 tasks
  are graded by a model against a rubric; the part we read gives no agreement figure with
  human graders. The appendices weren't read.
- **Ten tries at the same part** ([LinkedIn post][locci] by Dirk Molitor on a test by Carlo
  Locci; no paper or repo found). Two open-weight models wrote build123d scripts for 18 parts
  over 1,080 runs, against a pass threshold fixed beforehand. A single attempt was right 61 to
  69% of the time; 83 to 94% of tasks were solved at least once in ten.
- **cad-agent** (table above). Without help, 41% of first attempts ran without an error but
  were wrong, and 13% passed. A hand-written guide raised the pass rate within five attempts
  from 59% to 76% over three runs; lessons the agent wrote for itself brought no measured
  benefit.

**Our reading:** the first and third support the rule that green is necessary, not
sufficient. The second says our pilot's three runs per brief and tool are too few to rank
tools. **Effect on the plan:** none now; it bears on BENCH-3's run count.

**Added 2026-12-18: three papers where passing the visible checks did not mean passing.** Found
through [ai-agents-research][aar]; each was read in part (abstract and the first sections).
Figures are the authors' own.

- **[CADAgentBench][cadagentbench]** (200 public tasks: rebuild a part from drawings, or design
  one for a load). A rule-based verifier grades the geometry and load checks the agent has not
  seen. The best agent reaches 75.0% overall. The abstract says design agents "overfit in-loop
  checks and fail the final judge".
- **[CAE-Bench][caebench]** (80 tasks: write a solver that must also work on unseen cases). On
  the tasks whose physical inputs vary, the top-scoring model averages 52.49 on the public
  cases and 42.48 on the held-out ones.
- **[PySWBench][pyswbench]** (150 SolidWorks parts and 40 edits). From drawings,
  DeepSeek-V4.1-Flash's scripts executed for 77.33% of the parts but met only 33.75% of the
  requirements. An agent built on that same model does the grading, and this project rules
  out a model as judge; the authors report 99.35% and 93.67% accuracy against human labels on
  two test sets.

**Our reading:** CADAgentBench's design tasks show the concern behind plan §3.1 in practice:
agents tune a part to the checks they can see. CAE-Bench shows something related but
different, solvers that carry over poorly to new inputs. Both fit the held-out brief set
already planned (BENCH-3, item 6). `bench/run.sh` already leaves a brief's bounds out of the
prompt. **Effect on the plan:** none.

**Added 2026-12-26: more CAD benchmarks, published or revised in 2026.** Figures and licences
are as the authors state them; papers and pages were read in part and nothing was run here.
The first five never let a model decide the result. Each entry is Rank: adjacent (low).

| Benchmark | What it measures | Scoring and who decides | Size, licence |
|---|---|---|---|
| [Parametric CAD Bench v3][pcb3] ([validator][pcb3val]) | Agent in FreeCAD: text to part, create then edit, drawing to part | A programmatic verifier scores geometry similarity to a reference model and consistency with the specified parameters, as a continuous reward | 100 tasks; Apache-2.0 |
| [cad-silent-failure-bench][silent] ([paper][silentp]) | Text specification to build123d part, including an edit tier | The geometry kernel measures each requirement against a published tolerance band | 13 tasks, 122 checks; code MIT, data CC BY 4.0 |
| [CADEngBench][cadeng] | Parts from scratch, edits of supplied CAD, joints between two bodies | Deterministic: B-Rep validity, manufacturability checks, parameter changes, comparison with a reference linear-static analysis, joint kinematics; no LLM judge in the prompts we read | 300 parts (600 tasks) and 150 body pairs; benchmark licence and download not found in the paper |
| [Hephaestus-CCX][heph] | Engineering brief to a STEP file (20 single-part, 30 multi-part cases) | Typed geometry and FEA (CalculiX) requirements, each pass or fail; no reference match needed | 50 cases; new code and assets MIT (public location not found) |
| [neuralCAD-Edit][nce] ([data][ncedata]) | Editing a STEP model from video, speech, pointing and drawing | Human-judged: five CAD experts per edit, acceptance is primary. Also shape metrics against the requester's edit, and a model's ratings | 192 requests; code MIT, data CC BY-NC 4.0 |
| [Text2CAD-Bench][t2cb] ([data card][t2cbdata]) | Text to CadQuery, with fillets, shells, sweeps and lofts | Three tiers: shape and curvature metrics against a reference. Visual tier: **a vision-language model's rating is the score** | 600 tasks; CC BY 4.0 on the card, which releases 30% of prompts and no reference STEP files |
| [MUSE][muse] ([data][musedata]) | Text to multi-part assembly | Deterministic B-Rep checks of components, connections and clearances against a reference graph. **A vision-language model decides the functional check**, which counts towards joint success | 106 cases; CC BY 4.0 |
| [RealCADBench][realcad] | Part and assembly from text, drawing, product photo or render | Executability and two IoUs against a verified reference, plus **a model judge as one of four scores** | 12,632 tasks, 1,770 reported; licence follows the sources, download not found in the paper |

Does any of them check geometry against intent, not only against a reference mesh?
cad-silent-failure-bench and Hephaestus-CCX do, through written requirements. Parametric CAD
Bench and CADEngBench do both. neuralCAD-Edit asks experts. MUSE compares with a reference
graph. RealCADBench compares with a reference and adds a model judge. Text2CAD-Bench's visual
tier has written requirements but a model reads them.

**What this means for the gauge:**

- **cad-silent-failure-bench is close to our check layer.** It counts "silent failures": a
  valid solid, a claim of completion, and a failed requirement. Across four models, one-shot
  agents were silently wrong on 14.1% of attempts, and a loop that made them measure before
  claiming cut that to 3.2%. It is small, and its authors say so. It supports "green is
  necessary, not sufficient": a valid solid says nothing about the requirements.
- **Two results caution against a model as judge.** neuralCAD-Edit found its model ratings
  overstate AI edits against expert ratings (quality 0.50 against 0.10 for one model;
  acceptance 0.15 against 0.05).
  Text2CAD-Bench reports close model-to-human ranking agreement (Spearman 0.97), but weaker
  agreement on fine detail (0.55). MUSE checked its judge on 20 cases. This project rules out
  a model verdict either way (`.claude/rules/verification-honesty.md`).
- **Ideas, recorded only:** CADEngBench perturbs a part's parameters and checks that it still
  behaves, which is near the plan's regenerated-part case (§3). Hephaestus-CCX states
  requirements as typed pass or fail items, much like a brief's bounds.

**Effect on the plan:** none. Parametric CAD Bench (Apache-2.0) is a candidate external task
set for `bench/`, beside CADGenBench, if BENCH-3 ever needs one.

**Testing the checker itself.** cad-agent's checker must pass all 30 references and reject 61
deliberately broken copies, each for the expected reason. Workflow-CAD's README describes the
same for its graders: each altered reference must fail exactly the items it was altered to
fail. Our known-bad controls (§3) do this on a smaller scale. Workflow-CAD's code is
PolyForm Noncommercial and its benchmark data CC BY-NC 4.0, so neither can be reused here.

## 3. Where this repo stands (2026-11-14)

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
  against a stable contract (plan §3.1 ICP), not one-shot briefs. Its sharpest point: blind
  labelling hides the design source, yet the real defects so far were found by reading it.
  Hence the rubric's `unsure`.

## 4. ArchLang's evaluation, the most developed one we found (read 2026-11-15)

[ArchLang](https://github.com/ChanMeng666/archlang) (see [landscape §3.7](landscape-bim.md#37-bim--three-regimes-ifc-adopted-behind-a-data-gate))
measures whether a model writes valid, sound and intent-matching floor plans from a brief.
This is read from its `eval/` and `dataset/` READMEs and `eval/results.md`. What it does that
we don't yet do:

- **Version the ruler.** Every result is stamped with the judge's version. A rate is never
  compared across a judge change: fixing the judge alone moved its one-shot intent rate from
  9% to 50%, with no model change.
- **Separate the tool's dividend from the model's.** Tier L0 scores the model's first
  output; L1 re-scores it after deterministic fix and repair, with no model involved.
  Feedback loops (L2) are compared against equal-token-budget resampling, with the analysis
  pre-registered before the one live run.
- **Use infeasible briefs.** Some briefs can't be satisfied, and the correct answer is to
  say so and name the conflicting requirements. A plan that passes the validator anyway scores
  0, because it has quietly changed the user's numbers ("constraint laundering"). The
  conflict set is derived arithmetically, not asserted in prose.
- **Plant faults in CI.** Plans with known defects (a blocked doorway, an off-wall door,
  furniture through a wall) must be caught.
- **Be honest about contamination.** The eval briefs have been public in the repo, so they're
  called "a public regression fixture, not a holdout". A synthetic dataset (CC0) carries a
  fixed canary string so leakage into training data can be detected.
- **Fix the rubric before the grades,** keep a pre-registered second rater with human
  adjudication, and report Wilson intervals.

Its offline scorecard (judge v2, 26 briefs): 26/26 compile, 23/26 match intent, 4/26 are
lint-clean.

**Ideas this suggests here, recorded only:**

- an infeasible brief (bounds no part can meet) among the controls
- a gauge-version stamp in each run's provenance, so verdicts aren't compared across gauge
  changes
- planted-defect parts in the blind sheet (§2 has two projects that test their checkers this
  way)
- more runs per brief, with the spread reported, before comparing tools (§2)
- calling the current public briefs a regression fixture, not a held-out set

Not read at source, not cited: the SWE-bench Verified announcement, CAD-Coder,
CAD-Assistant. An anonymous unpublished submission seen during the search is deliberately
left out.

[cgb-valid]: https://github.com/huggingface/cadgenbench/blob/main/docs/metrics/cad_validity.md
[cgb-iface]: https://github.com/huggingface/cadgenbench/blob/main/docs/metrics/interface_match.md
[mistral-nv]: https://mistral.ai/news/mistral-nvidia-ai-for-industrial-engineering/
[wfcad]: https://github.com/workflowcad/Workflow-CAD
[gyam]: https://github.com/TheGyam/cad-agent
[ple]: https://arxiv.org/abs/2610.30537
[plerepo]: https://github.com/google-research/ple
[aar]: https://github.com/qte77/ai-agents-research
[cadagentbench]: https://arxiv.org/abs/2612.06015
[caebench]: https://arxiv.org/abs/2611.21273
[pyswbench]: https://arxiv.org/abs/2611.40526
[locci]: https://www.linkedin.com/posts/dirk-molitor_if-you-thought-the-biggest-challenge-in-agentic-ugcPost-7538165792748568576-SxL7/
[pcb3]: https://arxiv.org/abs/2611.02659
[pcb3val]: https://github.com/gNucleus-AI/freecad-validator
[silent]: https://github.com/rodriguescarson/cad-silent-failure-bench
[silentp]: https://arxiv.org/abs/2611.10063
[cadeng]: https://arxiv.org/abs/2608.09296
[heph]: https://arxiv.org/abs/2605.17448
[nce]: https://autodeskailab.github.io/neuralCAD-Edit
[ncedata]: https://huggingface.co/datasets/autodesk/neuralCAD-Edit
[t2cb]: https://arxiv.org/abs/2605.18430
[t2cbdata]: https://huggingface.co/datasets/AICAD/Text2CAD-Bench
[muse]: https://arxiv.org/abs/2605.28579
[musedata]: https://huggingface.co/datasets/dongxiaoyu/MUSE
[realcad]: https://arxiv.org/abs/2609.03773
