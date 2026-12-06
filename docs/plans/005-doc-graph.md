---
title: Plan 005 — an entry-level graph of the landscape docs
purpose: Record the owner's approval of #152, the narrow reversal of plan 004, and the build, which waits on THEME
created: 2026-12-06
updated: 2026-12-06
status: approved — build waits on plan 001 row THEME
---

# Plan 005: an entry-level graph of the landscape docs

Tracking issue: [#152](https://github.com/qte77/agentic-cax-gauge/issues/152).

## Handoff: read this first

**State on 2026-12-06:** the owner approved #152 ("#152 approved", 2026-12-06). This file is the
first step that #152 asks for. Nothing is built yet.

**What to do next, in order:**

1. Wait for THEME (plan [001](001-v0.md) §5) to merge. The graph page uses THEME's brand tokens
   and dark mode, so building it first would mean restyling it later. THEME still needs the owner
   to pass on the kit version. Kit PR qte77/qte77#242 merged on 2026-11-26.
2. In a dedicated agentic-cax-gauge session, not an ai-agents-research session, build row G1
   below. Write the failing tests first.
3. Strike G1 in the PR that ships it, close #152 and set this file's status to closed.

The second timing condition in #152 is met. That condition was that ai-agents-research plan 0021
closes first. Plan 0022 (`2026-12-05-0022-otel-falsify-enrich-and-carryover.md`, read on
2026-12-06) records that 0021 closed with every agent row shipped except N177.

**Owner gates:** none beyond THEME's own.

**Watch-outs:**

- Plan 001 says that no row may add a CDN or other third-party runtime request. Vendor
  vis-network and keep its licence header.
- The Pages workflow uploads `site/` as committed and has no build step
  (`.github/workflows/pages.yml`). Commit the graph data. Changing that workflow would need the
  stronger review tier.
- Treat the ai-agents-research files as a pattern to copy, not a module to import. Its hub/topic
  layer has no counterpart here.

## The decision: a narrow reversal of plan 004

[Plan 004](004-landscape-split.md) records that the owner was told not to adopt front-matter
schemas, validators, a graph or monitors. As #152 asks, plan 004 is left unedited. The owner's
approval of #152 on 2026-12-06 reverses that decision **for the graph only**:

- **Reversed:** a static, entry-level graph page, built without an LLM.
- **Not reversed:** front-matter schemas, doc validators and monitors. #150 proposes monitors
  and needs its own decision. The graph's output schema checks the generated JSON only. It is
  not a front-matter schema, and the docs gain no front matter.

**Reason:** the owner's approval gives no reason beyond #152. #152 argues one: the hub's
`### Entry index` in `docs/reference/landscape.md` is already one structured source (106 rows,
counted on 2026-12-06). Its entries, grouped by section and linked by cross-references between
sections, would show more than a graph of the repo's few landscape docs.

## Source map

The ai-agents-research files below were checked on its `origin/main` on 2026-12-06. They shipped
in ai-agents-research#554 on 2026-09-30.

| ai-agents-research | Role | Here |
|---|---|---|
| `.github/scripts/build-doc-graph.py`, `.github/scripts/lib/doc_graph.py` | Stdlib-only build, writes the JSON | `scripts/build_doc_graph.py` (default) |
| `docs/schema/doc-graph.schema.json` | Checks the output | Assertions in the test. `pyproject.toml` has no `jsonschema`, so don't add one for this |
| `tests/test_doc_graph.py` | Test pattern | `tests/test_doc_graph.py` |
| `ui/doc-graph.html` | The page | `site/graph/index.html` (default) |
| `ui/vendor/vis-network.min.js` | vis-network 9.1.6, Apache-2.0 or MIT (dual), header kept | `site/graph/vendor/vis-network.min.js`, site only, not in the wheel |

Other files G1 touches:

- `docs/reference/landscape.md`: the `### Entry index` is the input (columns Entry · § · Added or
  read at source · Rank).
- `site/index.html`: the link to the page.
- `scripts/release_smoke.py`: add the page to `PAGES`.
- `Makefile`: a target that rebuilds the JSON.

## Remaining work: the only list of what is open

| ID | Item | Gate | Done-when |
|---|---|---|---|
| G1 | **Entry-level graph page.** Nodes are the Entry index rows, grouped by their § cell. Edges link each entry to its section. Cross-section links are added only where an entry's own text links to another section. A stdlib build writes `site/graph/doc-graph.json`. vis-network draws the page, with THEME's tokens and dark mode | agent, after THEME (plan 001 §5) | PR merged. A test fails if a fresh build differs from the committed JSON, and it checks the output's shape. Running the build twice gives identical bytes. A Makefile target rebuilds the JSON. vis-network is vendored under `site/graph/vendor/` with its licence header kept. No CDN or third-party URL appears in the built `site/graph/` (grep), and the page has zero `network_failures` when served from 127.0.0.1. It is linked from `site/index.html` and listed in `release_smoke` `PAGES`, and `make release_smoke` is clean. A dark-scheme screenshot has been checked by eye |

The table's defaults (paths, edge rule, committed JSON) are proposals. The owner can override
them in review.
