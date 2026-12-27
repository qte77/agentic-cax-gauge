---
title: Plan 007 — the intent view and the section view
purpose: Onboard the next session to build `--intent` and `--section` with workers in parallel worktrees, without re-mapping the code
created: 2026-12-25
updated: 2026-12-26
status: done — built 2026-12-26; W-INTENT (#210), W-SECTION (#211) and W-WIRE (#212) shipped; owner gate G1 answered 2026-12-26 (#214)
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

**State on 2026-12-26:** the owner answered "Build now, lead here (Recommended)", so this
session leads. W-INTENT shipped in #210, W-SECTION in #211 and W-WIRE in #212. G1 was asked
once the sample was live; the first ask timed out, and on the second the owner answered
"Shows in both views" (recorded in plan 001 row VIEWS, #214). Nothing in this plan is open.
Notes for W-WIRE from W-SECTION: `render_views` raises `ValueError` on an axis other
than x, y or z even when rendering is skipped, so the CLI turns that into exit 2; a bad or
out-of-bounds offset is caught only by the page (render `FAIL`; unnoticed when render is
`SKIP`); `page_url` takes `view=None` with a section.
Open PR: #187 (dark orbit canvas), **on hold by the owner**; it edits
`src/caxgauge/viewer/index.html` and `viewer/README.md`, W-SECTION's files, and the site viewer
copies, so expect a conflict there later. Leave #187 alone. **Update 2026-12-27 (owner: "Update and squash"):** #187 merged with main merged in and all 20 site viewer copies re-copied, the 16 M3 ones included.

**Do this, in order:**

1. **Now, in parallel:** start **W-SECTION** and **W-INTENT**, one worker each, briefs below.
   Their files do not overlap (see [File ownership](#file-ownership)). Each worktree starts from
   `origin/main`: `git worktree add -b <branch> /tmp/caxgauge-wt/<name> origin/main`.
   Give each worker its worktree's path and tell it to work only there: one worker per
   worktree, never two in one, and never in the main checkout.
2. **Merge both** as they come in, in either order. Neither changes what the CLI does, so neither
   needs a CHANGELOG entry; W-WIRE writes one for the whole feature. Workers don't edit this
   plan: before you merge a worker's PR, add a commit to its branch that strikes its row. The
   two rows are adjacent lines, so the second PR needs `origin/main` merged in first; resolve
   that conflict yourself and check the worker's changed lines are still the reviewed ones.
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
  set; a skipped run does not count. Paste the summary line of a run that ran and passed into
  the PR body.
- One fresh sonnet reviewer, given the diff and not your conclusion.
- Squash-merge pinned to the reviewed head commit, after all six checks pass: CodeFactor, make
  validate, lychee, markdownlint, CodeQL and Analyze (python).
- Remove the worktree and the local branch. GitHub deletes the remote branch on merge.
- Strike the row below in the same PR that ships it.

**Rules that bind every worker** (`.claude/rules/verification-honesty.md`):

- Both views are aids for the human. Neither is a check and neither gates: no view can turn
  `fail` or `preflight-only` into `review`. The one way a view touches the verdict is D4: a
  section the user asked for that fails to capture fails the render, as any missing view does.
- The word "verified" does not appear in any output.
- Without `--intent` and `--section` nothing changes: `report.json` gets no new key (not even
  `"intent": null`), the HTML no new markup or CSS, and no extra PNG is written. Test it as
  `tests/test_report.py` 190-193 does for `--orbit` (the JSON compared as text).
- No CDN or other third-party request at runtime; the viewer uses the vendored three.js only.
- Don't open `bench/blind-key.csv`. Don't touch `site/bench*/`.

## Remaining work

| # | Item | Gate | Done-when |
|---|---|---|---|
| ~~**W-SECTION**~~ | ~~Section view in the viewer and the renderer (brief below)~~ | agent | **Shipped in #211:** the viewer takes `section=<axis>[@<offset>]`, clips with one plane and draws the cut as an unlit `BackSide` cap facing the camera (D3); `render_views(..., section=...)` captures one extra PNG named as D2 and D8 say; an offset on, outside or within two nudges of the bounding box, a non-number, or `section` with `orbit=1` fails the page (D7, D10), so the render fails (D4); browser tests cover all three axes, the cap and part pixels with the label left out, the coplanar case, the bbox margin and float32 bounds; `make test_browser` ran and passed; the four uncut presets rendered byte-identical on main and the branch (D9 lead check) |
| ~~**W-INTENT**~~ | ~~Intent file model and the report table (brief below)~~ | agent | **Shipped in #210:** `load_intent` raises one `ValueError` naming the file and the problem (missing or empty `name`, no features, unknown or duplicate keys, non-strings, bad JSON or text); `build_report(..., intent=...)` puts the escaped table captioned "Claimed by the design, not checked" after the views, and `report.json` gets an `intent` key; without `intent` the JSON and HTML are unchanged (a test compares them as text); the verdict is the same either way |
| ~~**W-WIRE**~~ | ~~CLI switches, docs, sample (brief below)~~ | agent | **Shipped in #212:** `--intent FILE` and `--section AXIS[@OFFSET]`, both parsed in argparse so a malformed intent file, axis or offset exits 2; CLI tests show `--section` reaches `render_views` and its figure lands in the report, `--intent` adds the table, and without either switch `report.json` and `report.html` are equal to the old output; README switch table, CONTRIBUTING and CHANGELOG describe both; `make site` builds the pipette-mount sample with the claims table (D11) and a cut at z 38.5, all four sample directories regenerated; `make test_browser` ran and passed, release smoke included (5 images on the pipette-mount page) |
| ~~**G1**~~ | ~~Owner looks at the pipette-mount sample~~ | owner | **Answered 2026-12-26 (#214):** "Shows in both views"; recorded in plan 001 row VIEWS, which is struck |

## Owner gates

- **G1, after W-WIRE merges.** One AskUserQuestion. Summary: the pipette-mount report now shows
  the design's claimed features and a cut across the barrel at the ejector cutout's height; the
  defect the owner said would show in both views is the ejector cutout that removes nothing
  inside the 20.6 mm bore. Ask: does the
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
  (the existing path in `render_views`), so the verdict becomes `fail`. This is the one exception
  to "a view never touches the verdict", and it only ever makes the verdict worse: a view the
  user asked for and did not get must not pass quietly.
- **D5, not built:** ghost overlays of the claimed features in the viewer, and an interactive cut
  in the orbit. Trigger to reopen: the owner asks for one at G1.
- **D6, who adopts the switches:** `make site` uses both for the pipette-mount sample only.
  `bench/m3-so101.sh`, `bench/run.sh` and `bench/rescore.sh` do not; the M3 reports stay as
  reviewed.
- **D7, a cut that misses the part (lead, 2026-12-26):** an offset at or beyond the mesh's
  bounding box on that axis (`offset <= min` or `offset >= max`), or `section` together with
  `orbit=1`, makes the viewer call `fail()`. The
  capture then fails and D4 applies. A section that shows the uncut part or nothing would
  otherwise pass under a label that says it was cut. D10 tightens the bound.
- **D8, the cut is named in the report (lead, 2026-12-26):** `render_views` names the section
  view after the switch as given: `section-z` for a cut through the bounding-box centre,
  `section-z@38.5` with an offset. The report's caption and `report.json` already show a
  view's name, so `report.py` does not change; the file name stays as D2 says. W-SECTION
  owns this.
- **D9, tests for the cut (lead, 2026-12-26, from an independent read of the plan):** the
  browser test runs on all three axes, since `y` keeps the other half and a sign error would
  hide on an untested axis. It also checks that cap-coloured pixels appear and that part
  pixels remain, since a blank render also differs from the uncut one. Before merge, the lead
  renders one preset without `section` on `main` and on the branch and checks the pixels match.
  The cap is a second, unlit `BackSide` mesh. The viewer README says it reads true only when
  the watertight check passes, and how feature edges on the far wall show across it.
- **D10, a face on the cut (lead, 2026-12-26, from the W-SECTION spike):** a face lying
  exactly on the cut speckled between cap and part colour, showing material that is not
  there. The clip plane sits one nudge (1e-4 of the bounding-box radius) inside the kept
  half, so such a face is removed whole; the label and file name keep the asked offset.
  An offset must lie more than two nudges inside the bounding box, else D7 applies: nearer a
  side the nudged plane would cut nothing or everything, and STL's float32 storage can round
  a typed side value to just inside the stored bound. A part thinner than four nudges on the
  cut's axis therefore fails even at its centre; it fails loudly, never as a blank pass.
- **D11, what an intent file holds (lead, 2026-12-26, from the W-WIRE review):** each
  feature says what the design source claims (its docstring, comments, names and
  parameters), never what analysis of the built geometry found. A claim rewritten to
  match the built shape hides the gap between claim and geometry that the table beside
  the views exists to show. The sample's barrel hole is therefore described as the
  source cuts it, without saying whether it passes through the plate.

## File ownership

| File | Owner |
|---|---|
| `src/caxgauge/viewer/index.html`, `src/caxgauge/viewer/README.md` | W-SECTION |
| `src/caxgauge/verify/render.py`, `src/caxgauge/verify/substrate.py`, `src/caxgauge/verify/types.py` | W-SECTION |
| `tests/verify/test_render.py`, `tests/verify/test_substrate.py`, `tests/verify/test_types.py` | W-SECTION |
| `src/caxgauge/intent.py` (new), `tests/test_intent.py` (new) | W-INTENT |
| `src/caxgauge/report.py`, `tests/test_report.py` | W-INTENT |
| `src/caxgauge/cli.py`, `tests/test_cli.py`, `Makefile`, `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md` | W-WIRE |
| `scripts/release_smoke.py`, `tests/test_release_smoke.py` | W-WIRE |
| `tests/fixtures/pipette_mount.intent.json` (new); `site/good-box/`, `site/boss-intended/`, `site/boss-buggy/`, `site/so101-pipette-mount/` (all four, since `make site` rewrites them) | W-WIRE |
| `docs/plans/001-v0.md`, this plan | lead only |

The table keeps the two parallel workers apart. W-WIRE runs alone after both have merged, so it
may also change wording in their files where the fifth image makes it wrong (for example "the
four views" in `report.py` `_orbit_html`); it names each such change in its PR.

## Code, file and source map

Line numbers as of `9b97d08`. Re-check with `grep -n` before editing; they drift.

### CLI — `src/caxgauge/cli.py` (113 lines)

- `_existing_file` 48 (the type for file switches, reuse it for `--intent`), `_parser` 56-76
  (`--source` at 63-68 is the pattern for `--intent`), `main` 79-109.
- `main` runs `preflight` → `browser_load_check(mesh)` → `render_views(mesh, out)` →
  `build_report(..., source=args.source)` → `write_report(report, out, orbit=args.orbit)`.
- Exit codes `_EXIT` 20: `review` 0, `fail` 1, `preflight-only` 3; argparse usage errors exit 2.

### Report — `src/caxgauge/report.py` (277 lines)

- `class Report` 34 (add `intent`), `build_report` 53-91 (keyword `source` is the pattern),
  `write_report` 94, `_as_json` 121, `_source_html` 232-242 (the pattern for `_intent_html`:
  escaped, captioned "Not checked"), `_as_html` 245-277 (the views `div`, then the orbit, then
  the source, then the checks table).
- Verdict logic is in `build_report` 78-82: any `FAIL` → `fail`; a skipped render →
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
  `main` 408-437 (`WebGLRenderer` 418; one `render` call, then `data-state="rendered"`).
- Query-parameter contract and camera presets: `src/caxgauge/viewer/README.md` (§Camera
  presets 34, §Framing, §Determinism).
- Vendored three.js r186 in `viewer/vendor/three.module.js`. Its shader code contains
  `clippingPlanes`, and the renderer checks `localClippingEnabled`. The current three.js API
  docs were not read for this plan.

### Tests and fixtures

- `tests/test_cli.py`: the `rendered` fixture 24-36 fakes `render_views(mesh, out)` (it must
  accept the new keyword once W-WIRE passes it);
  `test_source_option_puts_the_design_script_in_the_report` 110; `test_usage_errors_exit_2` 130;
  `test_orbit_switch_copies_the_viewer_beside_the_report_and_default_does_not` 136 (compares the
  parsed JSON, not the HTML).
- `tests/test_report.py` (23 tests; 190-193 compares `report.json` as text with and without
  `--orbit`), `tests/verify/test_render.py` (`_decode_png` 224, for pixel comparisons),
  `test_substrate.py`, `test_types.py`, `test_browser.py`.
- `scripts/release_smoke.py` 71-76: `PAGES` fixes how many images each sample page shows (4 for
  the pipette mount); `tests/test_release_smoke.py` runs it under the `browser` marker.
- Markers in `pyproject.toml` 84-88: `cad`, `browser`, `ifc`; `make test` excludes them.
- Fixtures: `tests/fixtures/feature_absorbed_buggy.stl` and `feature_absorbed_intended.stl` (a
  boss lost in a fusion; the buggy one is the cut-test case), built by `make_fixtures.py`.

### Build and samples

- `Makefile`: `SO101 ?= ../so101-biolab-automation` 114 (relative, so `report.json` stays free of
  machine paths), `validate` 85, `test_browser` 68, `site` 120-135 (it rewrites all four sample
  directories; the pipette-mount line is the last `expect`), `release_smoke` 149.
- `site/so101-pipette-mount/` is the sample W-WIRE extends. The so101 source is
  `../so101-biolab-automation/src/hardware/cad/so101/pipette_mount.py` (so101 at `6ca9ba0`): the
  barrel axis is Z; the plate spans z -2.5 to 2.5 and the clamp reaches z 47.5, so the bbox
  centre is z 22.5; `button_cut` at line 73, the ejector cutout, is centred at z 38.5 inside the
  bore. A 2 mm split gap runs through x = 0 (lines 67-70). So neither default cut shows the
  cutout: W-WIRE names the offset.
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
   fails the render per D4), and a `@pytest.mark.browser` test on `feature_absorbed_buggy.stl`:
   decode the PNGs (`_decode_png`), leave the label's area out, and show the cut differs from
   the uncut preset and two offsets differ from each other. A whole-image diff is not enough:
   the label text changes with the cut even when nothing is clipped.
3. Viewer: parse `section=<axis>[@<offset>]`; an invalid value calls `fail()` like an unknown
   view. Apply the plane per D3. The label names the cut (`section x @ 12.5 mm`). Without
   `section` the page renders exactly as before.
4. `viewer/README.md`: document the parameter and the camera pairing.
   D7, D8 and D9 bind this row too.
5. Run `make validate` and `make test_browser` (it must run and pass); open the PR with the
   browser summary line.

### W-INTENT

Branch `feat/intent-view`, worktree `/tmp/caxgauge-wt/intent`.

1. RED: `tests/test_intent.py`: a valid file loads; a missing `name`, an unknown key (at the top
   level, e.g. `featurs`, and inside a feature), a non-string value and invalid JSON each raise
   one error type with a message naming the problem. `tests/test_report.py`: with `intent` the
   HTML has the table, escaped (test with `<script>` in a value), captioned "Claimed by the
   design, not checked", and `report.json` carries the features; the verdict is the same with
   and without `intent`; without it `report.json` has no `intent` key and the HTML no intent
   markup or CSS (emit any new CSS only when intent is given, as `_ORBIT_STYLE` is).
2. `src/caxgauge/intent.py`: a pydantic model per D1 (`extra="forbid"`, strict strings) and
   `load_intent(path) -> Intent`. Raise `ValueError` with a short message; W-WIRE turns it into a
   usage error.
3. `report.py`: `Report.intent`, `build_report(..., intent=None)`, `_intent_html` placed right
   after the views, and an `intent` key in `_as_json` only when intent is given (unlike
   `source`, which always writes a key).
4. Run `make validate`; open the PR.

### W-WIRE

Branch `feat/views-cli`, worktree `/tmp/caxgauge-wt/wire`, from `origin/main` after both merged.

1. RED in `tests/test_cli.py`: `--intent` puts the table in the report; `--section z@5`
   reaches `render_views` (extend the `rendered` fake to record its keyword) and the section
   figure appears in the report; a malformed intent file exits 2; `--section` with a bad axis
   exits 2 (add both to `test_usage_errors_exit_2`); with neither switch the report is
   unchanged; `--section` with `--no-render` adds no PNG (the existing SKIP path).
2. `cli.py`: `--intent FILE` (help: "Claimed features, listed beside the renders (not
   checked)"), `--section AXIS[@OFFSET]` (help: "Also render a cut through the part (not a
   check)"); parse both in argparse `type=` functions so errors exit 2.
3. `tests/fixtures/pipette_mount.intent.json`: write the claimed features of
   `pipette_mount.py` in our own words (mount plate, clamp, barrel bore, clamp gap, ejector
   cutout, screw holes). Check the STL's bbox first (z -2.5 to 47.5 expected, as in the code
   map); then add `--intent` and `--section z@38.5`, a cut at the cutout's height, to the
   pipette-mount line of `make site`. `make site` looks for so101 at `../so101-biolab-automation`
   relative to the worktree; the lead creates a symlink `/tmp/caxgauge-wt/so101-biolab-automation`
   to the real checkout (an absolute `SO101=` would put machine paths into `report.json`). Run
   `make site` and commit all four regenerated sample directories.
4. `scripts/release_smoke.py` `PAGES`: the pipette-mount page now shows 5 images. Fix "the four
   views" wording where the fifth image makes it wrong (`report.py` `_orbit_html`, README).
5. Docs: README switch table (after `--source`), CONTRIBUTING if a command changed, CHANGELOG
   one entry for both views. The lead points plan 001 row VIEWS at the PR.
6. Run the full gate plus `make test_browser` (it must run and pass, release smoke included);
   open the PR. Then the lead asks G1.
