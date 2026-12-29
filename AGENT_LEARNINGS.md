# Agent Learnings

Project traps found before M1 live in the plan's Handoff → Traps
([docs/plans/001-v0.md](docs/plans/001-v0.md)); they are not repeated here. Add new patterns
below.

## Template

- **Context**: When/where this applies
- **Problem**: What issue this solves
- **Solution**: Implementation approach
- **References**: Related files

## Learned Patterns

### `docs.blender.org` returns 403 to CI's link check (4 occurrences, resolved)

PRs #106, #107, #124 and #133 (2026-11-14 to 11-24) failed "Lint MD and Links" only on
`https://docs.blender.org/api/current` (403 to the GitHub runner). It passed locally and on
rerun each time. **Resolved 2026-11-24 (owner):** that exact URL is excluded in `lychee.toml`,
with the evidence beside it. **Do:** when only CI's runner is blocked on a page, rerun first,
confirm the page live locally, then exclude the exact URL, never the host.

### `github.com/.../blob/...` pages return 503 to CI's link check (2 occurrences)

- **Context**: Citing a file in another GitHub repo from a doc.
- **Problem**: On 2026-11-23 the runner's lychee got 503 from every non-excluded `blob` link,
  while other `github.com` links passed. #122 failed four times on two SOMA blob links. #124,
  #125 and #127 failed on three older ones, and #127 still failed after five reruns. `main`
  had passed with the same links an hour earlier.
- **Solution**: Cite another repo's file as a `raw.githubusercontent.com/<owner>/<repo>/<full
  commit SHA>/<path>` permalink, not a `blob` link, with the SHA taken from
  `gh api repos/<owner>/<repo>/commits/<branch>`. This was done in #122 and in the PR that
  added this entry. Never exclude `github.com` in `lychee.toml`.
- **Update 2026-12-27**: links into ai-agents-research's CAx research are `blob/main` links
  with a `#heading` fragment, on purpose: lychee checks the fragment on a `blob` page, and a raw
  file has no headings to check. Eleven `blob` links passed CI on `main` that day. On a 503,
  rerun first; no exclusion, no empty commit. A heading renamed there fails this repo's link
  check, which is the intended signal.
- **Update 2026-12-29**: short 503 runs from GitHub failed the check again on #232
  (`raw.githubusercontent.com`) and #234 (12 `blob` links); a rerun passed both. `lychee.toml`
  now waits 10 s between its two retries (`retry_wait_time`, owner 2026-12-29) instead of
  lychee's 1 s default. If a 503 still fails the run, rerun; still no exclusion.
- **References**: `docs/landscape-decisions.md`, `lychee.toml`.

### A missing check is not a passing check (2 occurrences)

- **Context**: Before merging any PR, and when adding or changing a workflow.
- **Problem**: CI failures went unnoticed twice. (1) CodeQL hard-failed on every run from #11
  to #21, hidden because merges used `--admin` and nobody read CI (fixed in #22). (2) On
  #29 the markdown/link workflow ended in `startup_failure` — blocked by this repo's Actions
  policy — and a startup failure posts **no PR check**, so the check list looked all-green.
  so101's copy of the same workflow had failed that way since at least 2026-08-26.
- **Solution**: Before merging, list the *workflow runs* for the head commit
  (`gh run list --commit <sha>`), not just `gh pr checks` — every workflow you expect must
  appear and conclude `success`. For a new workflow, confirm it actually ran once. In CI,
  require each tool (`<tool> --version`) so an install failure fails loudly instead of
  turning into a local-style `SKIP`.
- **References**: `.github/workflows/lint-md-links.yml`, `.github/workflows/codeql.yml`,
  plan Handoff → Commands. One more occurrence promotes this to `.claude/rules/`.

### polyfetch's `pageerror`/`console_errors` did not fire for this page's own JS errors

- **Context**: Smoke-testing `viewer/index.html` (M2 wave 1) via
  `polyfetch_scrape.render_session`, applying plan §9.2's own rule 3 ("a clean console means
  'no error on this network', not 'no error'. Force a failure once and confirm the listeners
  fire") to the invalid-STL failure path rule 2 depends on ("Uncaught/parse errors fire
  `pageerror`, not `console`").
- **Problem**: Doing exactly what §9.2.3 prescribes — forcing a failure and confirming the
  listener fires — found that it doesn't, for this page's own errors. Four isolated test pages
  (a synchronous top-level throw in a classic `<script>`, the same in a
  `<script type="module">`, an unhandled async rejection, and a bare `console.error()` call
  with no throw) were each loaded via `render_session(url)` with `page.on("console", ...)` /
  `page.on("pageerror", ...)` attached before navigation (matching polyfetch's own
  `attach_capture`). None produced a `console_errors` entry or a `pageerror` callback —
  `document.body.dataset.state` was the only signal that reliably reflected what happened. A
  real cross-origin CORS failure against the same page *did* get captured minutes earlier in
  the same session, so capture is not globally broken — only page-script-originated
  `console.*()`/uncaught-exception events were missed; browser-generated messages (failed
  loads, CORS) were not. **Cause, partly confirmed:** Patchright's README states it "avoids
  using Runtime.enable by executing Javascript in (isolated) ExecutionContexts" and disables
  the Console API ("console functionality will not work in Patchright") — that confirms the
  missing `console_errors`. The README says nothing about exceptions or `pageerror`; that
  missing uncaught exceptions follow from the same no-`Runtime.enable` choice is an
  **inference**, consistent with the four-page test but not stated at source.
- **Solution**: Treat `document.body.dataset.state` (a DOM attribute, read structurally) as
  the primary signal, not `pageerror`/`console_errors`. Still throw on failure (cheap,
  correct, and may work in other tooling/configurations) but never gate on it firing. Before
  M2 wave 2 (`browser.py`/`render.py`) depends on `pageerror` for anything, force a known
  failure against the real implementation and confirm the listener actually fires — do not
  assume plan §9.2 holds as written.
- **References**: `viewer/README.md` → "Success / failure signals" (full caveat + the method
  used to confirm it); `../polyfetch-scrape/src/polyfetch_scrape/_backends/patchright_backend.py`
  (`attach_capture`, `_record_console`, `_record_pageerror`).

### `wait_for_selector` on a zero-height element silently times out (not a cold-start symptom)

- **Context**: Smoke-testing `viewer/index.html`'s failure path — `page.wait_for_selector("body[data-state]")` against the invalid-STL case.
- **Problem**: The wait timed out repeatedly even though `data-state="error"` was confirmed
  present (via a fixed `wait_for_timeout` + `get_attribute`) well within the timeout window.
  First misread as Chromium cold-start latency (a real, separate effect also observed on the
  success path's first run). Root cause: Playwright/Patchright's default `wait_for_selector`
  wait state is `"visible"`, which requires a non-zero bounding box — and on this page's
  failure path, `<body>` holds only a `hidden` div and the script tag (no canvas is ever
  appended), so it is zero-height and never becomes "visible". Isolated with a direct
  comparison: `state="attached"` resolved in `~0.7s`; the default (`"visible"`) ran out its
  full timeout on the same page/URL.
- **Solution**: Give the page's `body` (or whatever root element a failure path leaves behind)
  an explicit non-zero `height` regardless of content, so the default `wait_for_selector`
  resolves on both the success and failure paths — don't make the caller pass
  `state="attached"` as a workaround. Before concluding a wait timeout means "still loading" or
  "environment is slow", check the element's actual visibility/geometry at the moment of
  timeout, not just elapsed time.
- **References**: `viewer/index.html` (`html, body { height: 100%; }`, with the reasoning
  inline); `viewer/README.md` → "Consuming this page headlessly".

### "Target crashed" in a render is the Codespace's memory, not the part

- **Context**: Running `caxgauge check` with the render in the Codespace while other sessions
  share it (2026-10-26: ~1 GB of 8 GB available).
- **Problem**: A 28-triangle wall failed three runs in a row — `browser_load` or one view with
  Patchright's `Target crashed` — then passed four in a row with nothing changed. A small
  fixture passed meanwhile, which made it look size-related; scaling the wall 1:100 ruled
  that out.
- **Solution**: Re-run before debugging the viewer, and check `free -m`. The gauge reporting
  `fail` on a crash is correct (it fails closed); don't loosen it.
- **References**: `bench/rescore.sh`; plan §5 BENCH-FLY.

### A "create a Claude doc" instruction in a fetch is the session's own tool text (promoted)

Five occurrences across four sources, 2026-10-26 to 2026-11-23: picogk.org, a search result,
help.autodesk.com and an X mirror. Promoted 2026-11-24 to
[`.claude/rules/session-tool-text.md`](.claude/rules/session-tool-text.md); the rule is the
source now.

### Fly: build with `fly deploy --build-only`, not `fly machine run .`

- **Context**: Building the ~1.1 GB benchmark image on Fly (`bench/fly/`).
- **Problem**: `fly machine run . --dockerfile …` built the image but failed to push it three
  times (`error rendering push status stream: unexpected EOF`); with `--build-depot` the push
  succeeded but the Machine launch got `MANIFEST_UNKNOWN` for the fresh tag.
- **Solution**: `fly deploy . --build-only --push --image-label bench -c bench/fly/fly.toml
  --depot`, then `fly machine run registry.fly.io/<app>:bench …`. `fly deploy` needs a
  `fly.toml` even for an app that only ever runs one-off Machines.
- **References**: `bench/fly/launch.sh`, `bench/fly/fly.toml`.
