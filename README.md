# agentic-cax-gauge

> **Verifiable CAx for LLM/VLM agents.** Coding agents write parametric CAD code well but
> reason about 3D space badly — so this checks what geometry can cheaply prove, renders the
> rest for a human in one glance, and keeps the model advisory. **Green means "not obviously
> broken," never "correct."**

[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Status](https://img.shields.io/badge/status-M3%20review%20done%2C%20views%20built-blue.svg)](docs/plans/001-v0.md)
![Version](https://img.shields.io/badge/version-0.3.0-blue.svg)

**Status:** M2 closed — `caxgauge check` runs preflight, a browser load check and a
four-view render, and writes a review report. Its first real review (the so101 pipette mount:
every check green, four design defects found by the human) is the gate working as designed.
The M3 review is done: the human's answers are recorded for all 16 so101 parts with an
exported STL (one not checked, four unsure), and the render stays the primary gate. Two optional views now sit beside the renders when asked for: the
design's claimed features (`--intent`) and a cut through the part (`--section`,
[plan 007](docs/plans/007-views.md)). Wiring a
consumer repo waits until there is one. **[Sample reports](https://qte77.github.io/agentic-cax-gauge/)** —
two fixtures, the silent-fusion defect, the so101 parts, and the benchmark pilot. Start here: [`docs/README.md`](docs/README.md), the map of what to
read and in what order.

## What

A verification harness for agent-generated CAx: CAD now, BIM via IFC once a BIM user's data
lands, and CAE only as information for a human — never a gate. Three layers, in order of
trust:

1. **Cheap deterministic preflight** — file integrity, watertight/manifold, bounding box,
   volume. Trustworthy but *necessary, not sufficient*; catches the obviously-broken,
   including silent feature loss in boolean fusion when a volume band is supplied.
2. **Auto multi-view render as the primary gate** — the real check for the defects geometry
   cannot self-assert (a hole that isn't actually through, a mating feature off its datum).
   Makes the human glance instant.
3. **VLM as an assist** — annotates the render to draw the eye. Advisory only: it never
   gates and never auto-loops, and the system works fully with no model configured.

**v0 is layers 1 and 2 only.** The VLM assist is deferred precisely because the system is
designed to work without it. Also deferred until a real trigger: the regression-framed
`DesignSpec` (envelope, mass, two-sided clearance windows, for catching drift across
regenerations), CAD-backend dispatch, generation, slicer printability, and CAE.

## How

v0 takes an **exported mesh**, not a build script — the so101 and i3mega repos already export STL,
so the gauge reaches a real user without owning generation or CAD backends:

```text
$ caxgauge check part.stl --envelope 80,80,40 --volume-band 8540,8720
verdict: review
Green is necessary, not sufficient: these checks cannot see local defects. Look at the render and decide.
report: reports/part/report.html
```

| Switch | Meaning |
|---|---|
| `MESH` | Exported STL (Z-up, mm) |
| `--envelope X,Y,Z` | Max extents; without it the bbox check is `SKIP` |
| `--volume-band MIN,MAX` | Two-sided volume band (mm³); without it the volume check is `SKIP` |
| `--source FILE` | The part's design script (e.g. the build123d `.py`), shown escaped beside the renders so the reviewer compares intent with result; not a check, never changes the verdict |
| `--intent FILE` | A JSON list of the features the design claims the part has (`{"features": [{"name": …, "kind": …, "where": …, "size": …, "note": …}]}`, only `name` required, all strings), shown as a table captioned "Claimed by the design, not checked"; never changes the verdict. A malformed file is a usage error |
| `--section AXIS[@OFFSET]` | One more image: the part cut by one plane across `x`, `y` or `z`, at `OFFSET` mm (default: the bounding-box centre); an aid, not a check ([details](src/caxgauge/viewer/README.md)). A malformed value is a usage error. An offset outside the part fails the render, and goes unnoticed when nothing renders |
| `--out DIR` | Report directory (default `reports/<stem>`): `report.html`, `report.json` (with the mesh's `mesh_sha256`, a file identity only), one PNG per view (and one for `--section`); with `--orbit` also `viewer/` and `mesh.stl` |
| `--orbit` | Embed an interactive orbit beside the views, labelled as an aid (no verdict, no check results; the PNGs stay what a human decides from). Copies the 2.1 MB viewer and the mesh into `--out`, so it is off by default. It needs the report served over HTTP; opened from `file://` the report shows the PNGs only and says so. `make site` passes it |
| `--no-render` | Skip the browser load check and the render (the report says so loudly; the verdict is `preflight-only`) |

The verdict is `fail` (exit 1) if any check failed, otherwise `review` (exit 0) — a human
looks at the render and decides. A run with no render (`--no-render`, or no polyfetch) is
`preflight-only` (exit 3): nothing failed, but there is nothing for a human to decide on, so
it never borrows `review`'s exit 0. There is no "pass". Usage errors exit 2. An unsupplied
bound reports `SKIP`, never `PASS`, and is listed in the output and the report.

Python 3.12 + `uv`. Rendering and browser-side checks run through
[`qte77/polyfetch-scrape`](https://github.com/qte77/polyfetch-scrape), borrowed from its own
checkout rather than installed:

| Env var | Meaning |
|---|---|
| `CAXGAUGE_POLYFETCH_DIR` | Path to a polyfetch-scrape checkout (Chromium via its `make doctor`). Unset or missing: the browser and render checks report `SKIP`, never `PASS`, and `make release_smoke` exits 2 |

Later milestones add
regression checks, then **build123d**/OpenSCAD backends; optional VLM annotation via
[`qte77/vlm-toolkit`](https://github.com/qte77/vlm-toolkit) or any OpenAI-spec endpoint.

**Develop:** `make setup`, then `make validate` — the exact gate CI runs. Commands and
conventions: [CONTRIBUTING.md](CONTRIBUTING.md).

## Where it's going

v0 is three milestones, each independently shippable, plus one data-gated BIM milestone
([detail](docs/plans/001-v0.md#5-roadmap)):

| | | Done when |
|---|---|---|
| **M1** | Scaffold | `make validate` passes green on an empty package |
| **M2** | The honest gate | A human looks at a real part's render + verdict and decides |
| **M3** | Adoption | The so101 parts are reviewed (done 2026-12-24); wiring a consumer repo waits until one exists |
| **MB** | BIM preflight (IFC) — dormant until a BIM user's data lands | The gauge checks a real IFC model (schema, IDS, clash, per-element mesh) and a human decides |

The two optional views M3 chose, the design's claimed features and a cut through the
part ([plan 007](docs/plans/007-views.md)), are built. Now nothing starts without a stated trigger: a regression spec when a real part is
regenerated against a kernel bump, backend dispatch only if exported STLs prove
insufficient, and the deferred items above when someone is actually blocked. That list is
the whole outlook — there is no backlog hiding elsewhere.

## Why

Frontier VLMs are near chance on 3D spatial tasks (BLINK: humans 95.7% vs best VLM 51.3%;
VSI-Bench), and generic chain-of-thought does not fix it. So do not ask a model to eyeball
whether a part is right. Make the geometry assert what it cheaply can, render the rest fast
for a human, and keep the model advisory — an honest instrument, not a false-confidence
oracle. The original "authoritative oracle" framing was red-teamed and dropped; the
distilled kill case, the Goodhart paths it exposed, and the conditions that would kill this
design too are in [`docs/plans/001-v0.md`](docs/plans/001-v0.md) §3.1.

## Refs

- [Docs map](docs/README.md) · [v0 plan](docs/plans/001-v0.md) · [landscape + evidence](docs/reference/landscape.md)
- Intended first consumers (both archived): [so101-biolab-automation](https://github.com/qte77/so101-biolab-automation) · [i3mega-pipettebot](https://github.com/qte77/i3mega-pipettebot)
- Substrate: [polyfetch-scrape](https://github.com/qte77/polyfetch-scrape) (render/browser) · [vlm-toolkit](https://github.com/qte77/vlm-toolkit) (VLM)

## License

[Apache-2.0](LICENSE).
