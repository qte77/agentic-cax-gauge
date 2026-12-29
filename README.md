# agentic-cax-gauge

> **Verifiable CAx for LLM/VLM agents.** Coding agents write parametric CAD code well but
> reason about 3D space badly — so this checks what geometry can cheaply prove, renders the
> rest for a human in one glance, and keeps the model advisory. **Green means "not obviously
> broken," never "correct."**

[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Status](https://img.shields.io/badge/status-M3%20done%2C%20blind%20labels%20next-blue.svg)](docs/plans/001-v0.md#handoff--read-this-first)
[![Pages](https://img.shields.io/badge/Pages-live-blue.svg)](https://qte77.github.io/agentic-cax-gauge/)
![Version](https://img.shields.io/badge/version-0.3.0-blue.svg)

## What

A verification harness for agent-generated CAx: CAD now, BIM via IFC once a BIM user's data
lands, and CAE only as information for a human, never a gate. Three layers, in order of trust:

- **Cheap deterministic preflight:** file integrity, watertight/manifold, bounding box,
  volume. *Necessary, not sufficient*; it catches the obviously broken, including silent
  feature loss in boolean fusion when a volume band is supplied.
- **Auto multi-view render, the primary gate:** for the defects geometry cannot self-assert
  (a hole that isn't actually through, a mating feature off its datum). A human looks and
  decides.
- **VLM as an assist, not in v0:** it would annotate the render to draw the eye. Advisory
  only: it never gates, never auto-loops, and the system works fully with no model
  configured.

Deferred until a real trigger: the regression-framed `DesignSpec` (envelope, mass, two-sided
clearance windows, for catching drift across regenerations), CAD-backend dispatch,
generation, slicer printability, and CAE.

## How

v0 takes an **exported mesh** (STL), not a build script, so the gauge needs no generation or
CAD backend:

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

**Develop:** `make setup`, then `make validate` — the exact gate CI runs. Commands and
conventions: [CONTRIBUTING.md](CONTRIBUTING.md).

## Status

Current state, what comes next and what it waits on:
[plan 001's Handoff](docs/plans/001-v0.md#handoff--read-this-first).

## Site

[Sample reports](https://qte77.github.io/agentic-cax-gauge/) (fixtures, the silent-fusion
defect, the so101 parts, the benchmark pilot) ·
[landscape](https://qte77.github.io/agentic-cax-gauge/landscape/) ·
[graph](https://qte77.github.io/agentic-cax-gauge/graph/)

## Why

In 2024, frontier VLMs scored little above chance on basic visual perception, relative depth and
multi-view reasoning among it ([BLINK](https://arxiv.org/abs/2404.12390), 14 tasks: humans
95.7%, GPT-4V 51.3%, random guessing 38.1%; VSI-Bench), and generic chain-of-thought does not
fix it. So make the geometry assert what it cheaply can, render the rest for a human, and keep
the model advisory. On the first real part reviewed, every check was green and the human found
four design defects. The original "authoritative oracle" design was red-teamed and dropped:
[plan 001](docs/plans/001-v0.md) §3.1 has the kill case and what would kill this design too.

## Refs

- [Docs map](docs/README.md): what to read, in what order · [v0 plan](docs/plans/001-v0.md) and its [roadmap](docs/plans/001-v0.md#5-roadmap) · [landscape decisions](docs/landscape-decisions.md) · [changelog](CHANGELOG.md)
- Intended first consumers, both archived, so none is wired: [so101-biolab-automation](https://github.com/qte77/so101-biolab-automation) · [i3mega-pipettebot](https://github.com/qte77/i3mega-pipettebot)
- Substrate: [polyfetch-scrape](https://github.com/qte77/polyfetch-scrape) (render/browser) · [vlm-toolkit](https://github.com/qte77/vlm-toolkit) (VLM)

## License

[Apache-2.0](LICENSE).
