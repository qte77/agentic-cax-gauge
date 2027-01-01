# Docs map

Current state and what comes next: [plan 001's Handoff](plans/001-v0.md#handoff--read-this-first).
The reference docs are research you do not need to build.
Development workflow lives in [`../CONTRIBUTING.md`](../CONTRIBUTING.md), agent rules in
[`../AGENTS.md`](../AGENTS.md).

| Document | Status | Use it for |
|---|---|---|
| [`../README.md`](../README.md) | Live | What this is and why, in one screen |
| [`plans/001-v0.md`](plans/001-v0.md) | **Live** | The plan **and** the handoff — one file. Opens with a Handoff section (state, execution model, commands, non-negotiables, owner gates, traps), then Part I (§1-§5: goal, locked decisions, approach, architecture, roadmap), then Part II (§6-§13: executable detail, substrate traps, tests, reuse, risks, BIM preflight) |
| [`plans/010-t2s-adapter.md`](plans/010-t2s-adapter.md) | Proposed | G0 not given. Row A built in a draft PR (`bench/t2s_checks.py`, every row `SKIP`); rows B–D wait for G0. Read a nasa/T2S bracket case and a candidate STEP, run the checks the case files allow (solid validity, mass, keep-outs and hole depth, each one-sided check paired with fastener connection), report strength and first mode as `SKIP`, and render the part with its keep-outs |
| [`plans/009-docs-clarity.md`](plans/009-docs-clarity.md) | Closed | Clarify the public docs and put the landscape on GitHub Pages (#238): a landscape page built from the entry index, the site wording, the root README, the decision file's opening, machine paths out of the plans. Opens with its own handoff; four workers run in parallel worktrees. Changes no check |
| [`plans/008-landscape-refresh.md`](plans/008-landscape-refresh.md) | Closed | Refresh the reference landscape (CAD, CAE, BIM, benchmarks), one topic PR per doc, shipped 2026-12-26 (#216-#224). Workers researched in parallel worktrees, the lead merged serially. Changed no check |
| [`plans/007-views.md`](plans/007-views.md) | Closed | Build the intent view and the section view the M3 rule chose. Opens with its own handoff; two workers build in parallel worktrees, then one wires the CLI |
| [`plans/006-m3-orbit.md`](plans/006-m3-orbit.md) | Closed | The M3 reports rebuilt with the orbit, and the rest of the owner's M3 review. Opens with its own handoff; a worker builds in a worktree beside the lead |
| [`plans/005-doc-graph.md`](plans/005-doc-graph.md) | Closed | Doc graph, ORBIT, THEME and the upstream watch, built by parallel workers in worktrees |
| [`plans/004-landscape-split.md`](plans/004-landscape-split.md) | Closed | A short docs arc: split `reference/landscape.md` by topic, add an entry index, fold in an ECAD lead. Opens with its own handoff; three workers run in parallel worktrees |
| [`GLOSSARY.md`](GLOSSARY.md) | Reference | The project's own terms in one line each, linked to the document that owns each one |
| [`landscape-decisions.md`](landscape-decisions.md) | Reference | This project's decisions on the CAx landscape: backend verdicts, adjacent overlap ratings, the mitigations adopted and rejected, the upstream contribution stance, and the entry index `make graph` builds from |
| [ai-agents-research `docs/non-cc/cax/`](https://github.com/qte77/ai-agents-research/tree/main/docs/non-cc/cax) | Reference | The CAx research itself (landscape, adjacent projects, BIM, vendor AI, the engineering-AI map, benchmarks), moved there on 2026-12-27. The six old files under `reference/` are one-line pointers |
| [`reference/landscape-videos.md`](reference/landscape-videos.md) | Reference | §3.8 of the landscape, split out: agent-CAD videos, transcripts and model repositories |
| [`reference/cae.md`](reference/cae.md) | Reference | The owed CAE research. Read §1 before touching `verify/sim.py` — it disproved the plan's own reason for reserving that seam. Not needed to build v0 |
| [`reference/rendering-libraries.md`](reference/rendering-libraries.md) | Reference | The browser libraries the orbit viewer (three.js) and docs graph (vis-network) ship, pinned versions, licences, latest releases read 2026-12-19, and the alternatives weighed. Not needed to build |

## Start here

To **understand the project** — about 6 minutes, and you are done:

1. [`../README.md`](../README.md) — the pitch, one screen.
2. [`plans/001-v0.md`](plans/001-v0.md) **Part I** — stop at the divider. Within it, §3.1 is
   the distilled red-team: it killed the original "spec as authoritative oracle" design and
   everything else is downstream of it. If you read one section, read that one.

To **build**, continue: the plan's opening **Handoff** section for current state and
execution model, then Part II for the milestone you are on. [`src/caxgauge/viewer/README.md`](../src/caxgauge/viewer/README.md) is the
render page's URL contract.

## Conventions

- **One arc, one file.** A plan (`plans/NNNN-slug.md`) opens with its own handoff — current
  state, what's next, execution model, commands, non-negotiables, owner gates, traps — then
  the plan itself. No separate handoff file or ritual; a single file is easier to keep in
  sync than two that can drift, and "read the plan" is easier to follow than "read the plan,
  then also read its handoff." (Before 2026-09-18 this repo used a separate
  `handoffs/NNNN-slug.md` per plan — see the table below for where that content went.)
- **A new number means work shipped**, not "time passed" or "a new document got written".
  Closing an arc migrates the remainder forward — work is never stranded.
- **Superseded documents are deleted, not archived in place.** A stale doc that still reads
  as authoritative is worse than a missing one. Git history is the archive.
- Frontmatter carries `status` and `validated_links`. Reference-style links only, no bare
  URLs in prose.

## Removed, and where to find it

Superseded docs are deleted, not archived — this table is just the index back into git. It
lists **deleted files and relocated content only.** Renumbering and compression *within* a
live doc are not tracked: the current section is the answer, and git has the rest.

| Was | Now | Recover with |
|---|---|---|
| `reviews/001-wedge-red-team.md` | `plans/001-v0.md` §3.1 | `git show 2731ae3:docs/reviews/001-wedge-red-team.md` |
| `plans/002-polyfetch-integration.md` | `plans/001-v0.md` §9 | `git show f3a84b0:docs/plans/002-polyfetch-integration.md` |
| `plans/003-scaffold-and-preflight.md` | `plans/001-v0.md` §6-§7 | `git show f3a84b0:docs/plans/003-scaffold-and-preflight.md` |
| `handoffs/001`, `002`, `003` | `handoffs/001-v0.md` | `git show f3a84b0:docs/handoffs/<name>.md` |
| `plans/001` landscape + contribution stance | `landscape-decisions.md` | — |
| `reference/landscape.md` §3.2, §3.7, §3.8 (moved 2026-11-24) | `reference/landscape-adjacent.md`, `landscape-bim.md`, `landscape-videos.md` | `git show 97114bd:docs/reference/landscape.md` |
| `plans/001` upstream issue log, deferred-design essays | `plans/001-v0.md` §9 · §5 and §6 · `landscape-decisions.md` §4 | `git show c9c5d1a:docs/plans/001-v0.md` |
| `reference/landscape.md`, `landscape-adjacent.md`, `landscape-bim.md`, `vendor-ai.md`, `engineering-ai-map.md`, `benchmarking.md` (moved 2026-12-27) | ai-agents-research `docs/non-cc/cax/`; decisions in `landscape-decisions.md` | `git show e8c2104:docs/reference/<name>.md` |
| `handoffs/001-v0.md` | `plans/001-v0.md`, opening "Handoff" section | `git show 4bac16d:docs/handoffs/001-v0.md` |
