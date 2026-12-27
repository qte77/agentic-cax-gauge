---
title: Rendering libraries — what the pages use, what was weighed
purpose: Record which browser libraries the orbit viewer and the docs graph ship, their licences and current releases, and why the alternatives were not taken
created: 2026-12-19
updated: 2026-12-26
validated_links: 2026-12-19
status: reference — read 2026-12-19; no library change planned
---

Read on 2026-12-19; page sizes, graph counts and the section view updated 2026-12-26 after
plan 007. Versions and sizes come from the files in this repo; licences and latest
releases come from each project's own GitHub repo (`gh api repos/<owner>/<repo>/license` and
`.../releases/latest`).

## What we use

| Page | Library | Pinned | Notes |
|---|---|---|---|
| Orbit viewer, [`src/caxgauge/viewer/index.html`](../../src/caxgauge/viewer/index.html) (18,652 B) | [three.js](https://github.com/mrdoob/three.js) | r186 (`REVISION = '186'` in the vendored file; the vendor README records npm `0.186.1`) | `three.module.js` 662,772 B and `three.core.js` 1,458,113 B, unminified. The `STLLoader` add-on is vendored too. |
| Docs graph, [`site/graph/index.html`](../../site/graph/index.html) (12,130 B) | [vis-network](https://github.com/visjs/vis-network) | 9.1.6 (`@version` in the file header) | `vis-network.min.js`, 702,611 B. The data, `doc-graph.json`, holds 124 nodes and 124 edges. |

The orbit is hand-written pointer code in `index.html` (`pointerdown` with pinch handling).
`OrbitControls` does not appear in the page or in the vendored tree, which holds only
`examples/jsm/loaders/STLLoader.js`.

Both are vendored because the project allows no CDN or third-party runtime request, and a
render has to be offline and repeatable. See
[`src/caxgauge/viewer/vendor/README.md`](../../src/caxgauge/viewer/vendor/README.md).

## Licence and latest release

| Library | Licence (GitHub) | Latest release (GitHub) |
|---|---|---|
| [three.js](https://github.com/mrdoob/three.js) | MIT | r187, 2026-10-30 |
| [vis-network](https://github.com/visjs/vis-network) | Apache-2.0 (the file header says dual Apache-2.0 / MIT) | v10.2.0, 2026-12-18 |
| [Cytoscape.js](https://github.com/cytoscape/cytoscape.js) | MIT | v3.35.1, 2026-12-09 |
| [Sigma.js](https://github.com/jacomyal/sigma.js) | MIT | sigma@4.1.2, 2026-12-17 |
| [D3](https://github.com/d3/d3) | ISC | v7.9.2, 2026-11-03 |
| [3d-force-graph](https://github.com/vasturiano/3d-force-graph) | MIT | no GitHub release; newest tag v1.81.0 |

vis-network 10.0.0 (2025-07-12), per its release notes, reworked the package into a hybrid
ESM plus CJS build. The notes call it breaking only for edge cases, fixed by rewriting
imports.

## Alternatives, and why each was kept or dropped

This is the project's own assessment, not a benchmark.

- **three.js, kept for the orbit.** It loads STL directly and the page needs only a camera
  and pointer orbit, plus one clipping plane for the section view.
- **vis-network, kept for the graph.** It works out of the box at this size.
- **Cytoscape.js and Sigma.js.** Viable embedded-graph options. Not needed.
- **D3.** Would mean writing the layout ourselves.
- **A 3D force graph (3d-force-graph).** Dropped: nodes occlude each other, and it reads
  poorly on a phone at this size.
- **Section view: built 2026-12-26** ([plan 007](../plans/007-views.md), #211) with a
  three.js clipping plane on the renderer (`renderer.clippingPlanes` in the viewer page), no
  new library. The current three.js API docs were not read.

## Upgrade notes

- We pin vis-network 9.1.6; the latest is v10.2.0. A bump is not planned.
- Same for three.js: pinned r186, latest r187.
- Before any bump, read the release notes, then re-run the browser tests and re-record the
  vendored file hashes.
