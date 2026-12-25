---
title: Plan 007 — the intent view and the section view
purpose: Onboard the next session to build `--intent` and `--section` with workers in parallel worktrees, without re-mapping the code
created: 2026-12-25
updated: 2026-12-25
status: approved — not started; W-SECTION and W-INTENT can start in parallel
---

# Plan 007: the intent view and the section view

Tracking issue: [#17](https://github.com/qte77/agentic-cax-gauge/issues/17). Plan of record:
[001](001-v0.md), row VIEWS. The M3 decision rule says build both views, optional and hidden by
default ([006](006-m3-orbit.md), done). This plan builds them. It adds no check and no verdict
rule.

## Handoff: read this first

You are the **lead session**. Workers build, each in its own worktree under `/tmp/caxgauge-wt/`.
You create the worktrees, brief the workers, open or review their PRs, and merge. A worker
commits and pushes its own branch and never merges. Only you ask the owner, through
AskUserQuestion, with a short summary and a to-do list. A worker never asks the owner: when it is
blocked it stops and reports to you.

**State on 2026-12-25:** nothing is built. Main is at `9b97d08`. Open PR: #187 (dark orbit
canvas), **on hold by the owner**; it edits `src/caxgauge/viewer/index.html`, the file W-SECTION
owns, so expect a conflict there later. Leave #187 alone.

**Do this, in order:**

1. **Now, in parallel:** start **W-SECTION** and **W-INTENT**, one worker each, briefs below.
   Their files do not overlap (see [File ownership](#file-ownership)). Each worktree starts from
   `origin/main`: `git worktree add -b <branch> /tmp/caxgauge-wt/<name> origin/main`.
   Give each worker its worktree's path and tell it to work only there: one worker per
   worktree, never two in one, and never in the main checkout.
2. **Merge both** as they come in, in either order. Neither changes what the CLI does, so neither
   needs a CHANGELOG entry; W-WIRE writes one for the whole feature.
3. **Then W-WIRE**, serial, from the new `origin/main`: the two CLI switches, the docs, and the
   `make site` sample. Brief below.
4. **Owner gate G1** once W-WIRE has merged: the owner looks at the sample. See
   [Owner gates](#owner-gates).

**Each PR:**

- Topic branch and commits (`feat`, `fix`, `test`, `docs`). Strict TDD: the failing test is
  committed first or in the same commit as the code that makes it pass, never after.
- In its worktree run `make check_docs`, `make check_links` and `make validate`. `make validate`
  runs neither markdownlint nor lychee, which CI does.
- A change under `src/caxgauge/viewer/`, `render.py` or `browser.py` also needs
  `make test_browser`, which is not in CI. It prints `SKIP` when `CAXGAUGE_POLYFETCH_DIR` is not
  set; a skipped run does not count. Paste the summary line of a run that ran into the PR body.
- One fresh sonnet reviewer, given the diff and not your conclusion.
- Squash-merge pinned to the reviewed head commit, after all six checks pass: CodeFactor, make
  validate, lychee, markdownlint, CodeQL and Analyze (python).
- Remove the worktree and the local branch. GitHub deletes the remote branch on merge.
- Strike the row below in the same PR that ships it.

**Rules that bind every worker** (`.claude/rules/verification-honesty.md`):

- Both views are aids for the human. Neither is a check, neither gates, neither changes a verdict.
- The word "verified" does not appear in any output.
- Without `--intent` and `--section` the report and its JSON are unchanged (byte for byte, as
  `tests/test_cli.py` already tests for `--orbit`).
- No CDN or other third-party request at runtime; the viewer uses the vendored three.js only.
- Don't open `bench/blind-key.csv`. Don't touch `site/bench*/`.

## Remaining work

| # | Item | Gate | Done-when |
|---|---|---|---|
| **W-SECTION** | Section view in the viewer and the renderer (brief below) | agent | A viewer URL with `section=<axis>[@<offset>]` renders the part cut by one plane, the cut facing the camera; `render_views(..., section=...)` captures one extra PNG; a browser test shows the section PNG of `feature_absorbed_buggy.stl` differs from the same preset uncut; `make validate` passes and `make test_browser` ran (not skipped) |
| **W-INTENT** | Intent file model and the report table (brief below) | agent | `load_intent(path)` returns the parsed features or raises a clear error on a malformed file; `build_report(..., intent=...)` puts a table captioned "Claimed by the design, not checked" beside the views and the same data in `report.json`; every field escaped; without `intent` the HTML and JSON are unchanged; `make validate` passes |
| **W-WIRE** | CLI switches, docs, sample (brief below) | agent, after W-SECTION and W-INTENT | `caxgauge check --intent FILE --section AXIS[@OFFSET]` works; a malformed intent file or axis exits 2; README's switch table, CONTRIBUTING, `viewer/README.md` and CHANGELOG describe both; `make site` builds the pipette-mount sample with both views |
| **G1** | Owner looks at the pipette-mount sample | **owner** | The owner's answer is recorded in plan 001 row VIEWS, and that row is struck or reopened by it |

## Owner gates

- **G1, after W-WIRE merges.** One AskUserQuestion. Summary: the pipette-mount report now shows
  the design's claimed features and a cut through the bore; the defect the owner said would show
  in both views is the ejector cutout that removes nothing inside the 20.6 mm bore. Ask: does the
  report show it? Options: shows it in both views; shows it in one (which); shows it in neither.
  No "(Recommended)" and no suggested answer: this is a review answer, like the M3 asks. A
  timeout is not an answer; note it in the plan and ask again when the owner next writes.

No other owner gate. The defaults below are agent decisions: proceed with them, the owner can
override at G1.

## Decisions (agent-gated, with defaults)

- **D1, intent file format:** JSON, read with the standard library and validated with pydantic
  (already a dependency). Shape: `{"features": [{"name": "...", "kind": "...", "where": "...",
  "size": "...", "note": "..."}]}`. `name` is required; the rest are optional. Every value is a
  string: the file states claims in words, it is never parsed into geometry, so nothing can look
  as if it was measured. Unknown keys are an error, so a typo is not silently dropped.
- **D2, section switch:** `--section AXIS[@OFFSET]`, `AXIS` one of `x`, `y`, `z`; `OFFSET` in mm
  in model coordinates; without it the plane goes through the bounding-box centre. One plane, one
  extra PNG named `<stem>-section-<axis>.png`.
- **D3, camera for the cut:** each axis uses the preset that looks at the cut face, and the half
  nearer the camera is removed: `x` uses `right` (keeps x ≤ offset), `y` uses `front` (keeps
  y ≥ offset), `z` uses `top` (keeps z ≤ offset). A cut on the far side would produce a PNG that
  looks like the uncut view, which is why the done-when compares the two.
- **D4, a failed section capture:** it fails the render like any requested view that is missing
  (the existing path in `render_views`). The section view adds no check, but a view the user asked
  for and did not get must not pass quietly.
- **D5, not built:** ghost overlays of the claimed features in the viewer, and an interactive cut
  in the orbit. Trigger to reopen: the owner asks for one at G1.
- **D6, who adopts the switches:** `make site` uses both for the pipette-mount sample only.
  `bench/m3-so101.sh`, `bench/run.sh` and `bench/rescore.sh` do not; the M3 reports stay as
  reviewed.

## File ownership

| File | Owner |
|---|---|
| `src/caxgauge/viewer/index.html`, `src/caxgauge/viewer/README.md` | W-SECTION |
| `src/caxgauge/verify/render.py`, `src/caxgauge/verify/substrate.py`, `src/caxgauge/verify/types.py` | W-SECTION |
| `tests/verify/test_render.py`, `tests/verify/test_substrate.py`, `tests/verify/test_types.py` | W-SECTION |
| `src/caxgauge/intent.py` (new), `tests/test_intent.py` (new) | W-INTENT |
| `src/caxgauge/report.py`, `tests/test_report.py` | W-INTENT |
| `src/caxgauge/cli.py`, `tests/test_cli.py`, `Makefile`, `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md` | W-WIRE |
| `tests/fixtures/pipette_mount.intent.json` (new), `site/so101-pipette-mount/` | W-WIRE |
| `docs/plans/001-v0.md`, this plan | lead (each worker strikes only its own row here) |

W-WIRE adds a one-line note on `--section` to `viewer/README.md` only if W-SECTION's text does
not already cover the CLI; otherwise that file stays W-SECTION's.

## Code, file and source map

Line numbers as of `9b97d08`. Re-check with `grep -n` before editing; they drift.

### CLI — `src/caxgauge/cli.py` (113 lines)

- `_existing_file` 48 (the type for file switches, reuse it for `--intent`), `_parser` 56-76
  (`--source` at 63-68 is the pattern for `--intent`), `main` 79-109.
- `main` runs `preflight` → `browser_load_check(mesh)` → `render_views(mesh, out)` →
  `build_report(..., source=args.source)` → `write_report(report, out, orbit=args.orbit)`.
- Exit codes `_EXIT` 20: `review` 0, `fail` 1, `preflight-only` 3; argparse usage errors exit 2.

### Report — `src/caxgauge/report.py` (277 lines)

- `class Report` 34 (add `intent`), `build_report` 53-92 (keyword `source` is the pattern),
  `write_report` 94, `_as_json` 121, `_source_html` 232-242 (the pattern for `_intent_html`:
  escaped, captioned "Not checked"), `_as_html` 245-277 (the views `div`, then the orbit, then
  the source, then the checks table).
- Verdict logic is in `build_report` 77-81: any `FAIL` → `fail`; a skipped render →
  `preflight-only`; else `review`. Neither view may touch it.

### Render — `src/caxgauge/verify/render.py` (212 lines)

- `DEFAULT_VIEWS` 44, `render_views` 54-111 (loops the views through `viewer.page_url`, writes
  `<stem>-<view>.png`; any failed view → `FAIL`), `_capture_view` 114, `_build_command` 140
  (polyfetch `fetch --tier patchright --viewport WxH --wait-for-selector
  'body[data-state="rendered"]' --screenshot viewport`), `_is_valid_png` 193.

### Substrate — `src/caxgauge/verify/substrate.py` (78 lines)

- `POLYFETCH_ENV = "CAXGAUGE_POLYFETCH_DIR"` 22, `VIEWER_DIR` 25,
  `ServedViewer.page_url(view, *, width, height)` 34-39 (builds the query; add `section`),
  `serve_viewer(mesh)` 48.

### Types — `src/caxgauge/verify/types.py` (123 lines)

- `NECESSARY_NOT_SUFFICIENT` 13, `Status` 19, `CheckResult` 27, `RenderedView` 86,
  `RenderResult` 95 (validator at 112: a `PASS` has one view per requested view; a section view
  counts as requested).

### Viewer — `src/caxgauge/viewer/index.html` (448 lines)

- Constants 88-100 (`VIEW_PRESETS` 100), `parseParams` 113-133 (reads `mesh`, `view`, `w`, `h`,
  `orbit`; add `section`), `loadGeometry` 135, `frameCamera` 181, `buildScene` 241-269
  (`MeshStandardMaterial` 245, `EdgesGeometry` lines 255), `showLabel` 271, `startOrbit` 292,
  `main` 408-438 (`WebGLRenderer` 418; one `render` call, then `data-state="rendered"`).
- Query-parameter contract and camera presets: `src/caxgauge/viewer/README.md` (§Camera
  presets 34, §Framing, §Determinism).
- Vendored three.js r186 in `viewer/vendor/three.module.js`. Its shader code contains
  `clippingPlanes`, and the renderer checks `localClippingEnabled`. The current three.js API
  docs were not read for this plan.

### Tests and fixtures

- `tests/test_cli.py`: `test_source_option_puts_the_design_script_in_the_report` 110 and
  `test_orbit_switch_copies_the_viewer_beside_the_report_and_default_does_not` 136 (the
  default-unchanged pattern); `test_usage_errors_exit_2` 130.
- `tests/test_report.py` (23 tests), `tests/verify/test_render.py`, `test_substrate.py`,
  `test_types.py`, `test_browser.py`.
- Markers in `pyproject.toml` 83-86: `cad`, `browser`, `ifc`; `make test` excludes them.
- Fixtures: `tests/fixtures/feature_absorbed_buggy.stl` and `feature_absorbed_intended.stl` (a
  boss lost in a fusion; the buggy one is the cut-test case), built by `make_fixtures.py`.

### Build and samples

- `Makefile`: `validate` 85, `test_browser` 68, `site` 120-135 (the pipette-mount line is the
  last `expect`), `release_smoke` 149.
- `site/so101-pipette-mount/` is the sample W-WIRE extends. The so101 source is
  `../so101-biolab-automation/src/hardware/cad/so101/pipette_mount.py` (so101 at `6ca9ba0`): the
  barrel axis is Z; `button_cut` at line 73 is the ejector cutout, inside the bore.
- `bench/m3-so101.sh` builds the M3 reports; per D6 it is not changed.

### Prior notes

- `docs/reference/rendering-libraries.md` 55-57: the section route is three.js clipping planes.
- `docs/reference/landscape-adjacent.md` (SOMA entry): a section tool as prior art, GPL-3.0;
  nothing is copied from it.
- `bench/rubric.md` 49-58: the decision rule that chose both views.

## Worker briefs

Give each worker its brief, the [Handoff rules](#handoff-read-this-first), its rows of the
[file ownership table](#file-ownership), and the matching part of the code map. Not your
conclusions about how it will turn out.

### W-SECTION

Branch `feat/section-view`, worktree `/tmp/caxgauge-wt/section`.

1. **Spike first, report before building on it:** in the vendored r186, does
   `renderer.clippingPlanes` (global clipping) clip both the mesh and the edge `LineSegments`?
   And how do you make the cut read as solid? One way to try: a second mesh with a `BackSide`
   material in a distinct colour, so the inside of the cut wall shows as a cap. This is
   untested; if it does not work, say so and propose another.
2. RED: tests for `page_url(..., section=...)` (query carries it; absent when `None`), for
   `render_views(..., section=...)` (one extra requested view, file name per D2, a failed capture
   fails the render per D4), and a `@pytest.mark.browser` test: the section PNG of
   `feature_absorbed_buggy.stl` differs from the uncut PNG of the same preset.
3. Viewer: parse `section=<axis>[@<offset>]`; an invalid value calls `fail()` like an unknown
   view. Apply the plane per D3. The label names the cut (`section x @ 12.5 mm`). Without
   `section` the page renders exactly as before.
4. `viewer/README.md`: document the parameter and the camera pairing.
5. Run `make validate` and `make test_browser`; open the PR with the browser summary line.

### W-INTENT

Branch `feat/intent-view`, worktree `/tmp/caxgauge-wt/intent`.

1. RED: `tests/test_intent.py`: a valid file loads; a missing `name`, an unknown key, a
   non-string value and invalid JSON each raise one error type with a message naming the
   problem. `tests/test_report.py`: with `intent` the HTML has the table, escaped (test with
   `<script>` in a value), captioned "Claimed by the design, not checked", and `report.json`
   carries the features; the verdict is the same with and without `intent`; without it the HTML
   and JSON are unchanged.
2. `src/caxgauge/intent.py`: a pydantic model per D1 (`extra="forbid"`, strict strings) and
   `load_intent(path) -> Intent`. Raise `ValueError` with a short message; W-WIRE turns it into a
   usage error.
3. `report.py`: `Report.intent`, `build_report(..., intent=None)`, `_intent_html` placed right
   after the views, JSON in `_as_json`.
4. Run `make validate`; open the PR.

### W-WIRE

Branch `feat/views-cli`, worktree `/tmp/caxgauge-wt/wire`, from `origin/main` after both merged.

1. RED in `tests/test_cli.py`: `--intent` puts the table in the report; a malformed intent file
   exits 2; `--section` with a bad axis exits 2 (add both to `test_usage_errors_exit_2`); with
   neither switch the report is unchanged; `--section` with `--no-render` adds no PNG and says
   nothing is rendered (the existing SKIP path).
2. `cli.py`: `--intent FILE` (help: "Claimed features, listed beside the renders (not
   checked)"), `--section AXIS[@OFFSET]` (help: "Also render a cut through the part (not a
   check)"); parse both in argparse `type=` functions so errors exit 2.
3. `tests/fixtures/pipette_mount.intent.json`: write the claimed features of
   `pipette_mount.py` in our own words (mount plate, clamp, barrel bore, clamp gap, ejector
   cutout, screw holes). Add `--intent` and a `--section` through the bore to the pipette-mount
   line of `make site`, run `make site`, commit the regenerated `site/so101-pipette-mount/`.
4. Docs: README switch table (after `--source`), CONTRIBUTING if a command changed,
   CHANGELOG one entry for both views, plan 001 row VIEWS points to this PR.
5. Run the full gate plus `make test_browser`; open the PR. Then the lead asks G1.
