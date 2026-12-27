# viewer

Static three.js page that renders a single STL mesh for headless capture. No build step, no
server-side code — `index.html` plus vendored assets under `vendor/` (see
[`vendor/README.md`](vendor/README.md) for the pin + licence). This is the interface
`src/caxgauge/verify/browser.py` and `src/caxgauge/verify/render.py` (M2 wave 2) drive through
polyfetch/Patchright. It does not itself decide anything — it renders, and (per
[`.claude/rules/verification-honesty.md`](../../../.claude/rules/verification-honesty.md))
never emits a "verified" verdict of any kind. It ships inside the `caxgauge` package
(`src/caxgauge/viewer/`), so an installed consumer gets it; `serve_viewer` in
`verify/substrate.py` serves it at `/viewer/`.

## Serving

Any static file server works; from `src/caxgauge/`:

```bash
python3 -m http.server <port> --bind 127.0.0.1
```

Then open `http://127.0.0.1:<port>/viewer/index.html?mesh=...`. Both `localhost` and
`127.0.0.1` are fine — neither is SSRF-guard-checked by polyfetch as a seed URL (plan §9.1).

## URL contract

| Param | Required | Default | Meaning |
|---|---|---|---|
| `mesh` | **yes** | — | URL of the STL to load (binary or ASCII), fetched with `fetch()`. Relative or absolute. |
| `view` | no | `iso` | Camera preset: `front`, `iso`, `top`, `right`. Any other value is a failure (§ below). |
| `w` | no | `800` | Canvas width in px. |
| `h` | no | `600` | Canvas height in px. |
| `section` | no | off | `<axis>[@<offset>]`, `axis` one of `x`, `y`, `z`; cuts the part with one plane (below). |
| `orbit` | no | off | `1` turns on the interactive orbit for a human (below). `view` sets the start camera; `w`/`h` are ignored, the canvas fills the window. |

## Camera presets

CAD convention, **Z-up** (build123d and most STL exports), not three.js's own Y-up. Each
preset is a fixed camera position + screen-up axis; the
camera is always an **orthographic** camera, framed from the loaded mesh's bounding box so the
part fills the canvas regardless of its size (see "Framing" below) — there is no
pan/zoom/orbit, no user interaction, and no persisted camera state — unless `?orbit=1`, below.

| Preset | Looks along | Camera sits on | Screen-up |
|---|---|---|---|
| `front` | `+Y` | `-Y` axis | `+Z` |
| `right` | `-X` | `+X` axis | `+Z` |
| `top` | `-Z` (straight down) | `+Z` axis | `+Y` |
| `iso` | from `(1,-1,1)` normalized (front-right-top), toward the origin | — | `+Z` |

`front`/`right`/`top` are the classic axis-aligned engineering views; `iso` is a standard
isometric. Until 2026-10-11 the presets used three.js's Y-up, which swapped `top` and
`front` for a Z-up part; `tests/verify/test_render.py::test_real_render_views_follow_cad_z_up`
now pins the orientation by measuring each view's aspect ratio on a 20×15×10 box (it cannot
detect a mirrored view). Machine-frame vs. CAD-frame `+Y` remains a consumer-repo concern
(plan Handoff → Traps).

## Section view (`?section=`)

One plane through the part, so an internal feature can be seen. An aid for the human, never a
check. `offset` is in mm in model coordinates; without it the plane goes through the
bounding-box centre. The half nearer the camera is removed, and the axis picks the camera
(a `view` in the URL does not change the camera, but it must still be a known preset name, or
absent):

| `section` | Camera preset | Keeps |
|---|---|---|
| `x@o` | `right` | x <= o |
| `y@o` | `front` | y >= o |
| `z@o` | `top` | z <= o |

The framing is that of the uncut preset (the full bounding box), so the two line up, and the
label gains a line naming the cut (`section x @ 12.5 mm`). The page fails (`data-state="error"`)
on any other axis, on an offset that is not a number, is outside the mesh's bounding box on
that axis, lies on it or within two nudges of it, and on `section` together with `orbit=1`.
A part thinner than four nudges on the cut's axis (2e-4 of the bounding-box diagonal, about
0.28 mm for a 1 m square sheet) therefore fails even at its centre.

The plane is clipped one nudge (1e-4 of the bounding-box radius) inside the kept half, so a
face lying on the offset is removed whole instead of speckling; the label keeps the asked
offset. The two-nudge margin keeps the clipped plane inside the part, and also catches a
typed side value that STL's float32 storage rounds to just inside.

The cut face is drawn in one flat orange: a second, unlit mesh shows only back faces. Read it
with these limits:

- The cap reads true only when the mesh is closed with consistent winding, so only when the
  `watertight` check passes. A hole or a flipped face gives orange where there is no material,
  or none where there is.
- Feature edges on the far side of the cut solid can show as lines across the cap. Such a line
  is not a boundary or a gap in the cut face.

## Orbit mode (`?orbit=1`)

For a human looking around the part (the `--orbit` embed in the report). An aid, never a
check: it does not feed `render.py`, and the four fixed renders stay the primary gate. Same
scene as the presets (Z-up, orthographic, edge lines); drag rotates about the bbox centre
(Z stays up, pitch is clamped short of the poles), mouse wheel or two-finger pinch zooms,
double-click resets. The frustum is sized from the bounding sphere so the part fits from any
angle. It renders when the user acts, not in a loop, and sets the same `data-state`. Touch
drags rotate the part rather than scroll the page, so the embed's frame is height-limited to
leave room to scroll past it. The canvas wears the page's theme: `html[data-theme]` on the
embedding page if it is readable (same origin), else `prefers-color-scheme`, and it follows a
change while the page is open. Without `orbit=1` the page stays light, so the render gate's
pixels do not depend on the system scheme.

## Framing

The camera is orthographic and sized from the mesh's AABB: all 8 bounding-box corners are
projected into the camera's own view space, and the frustum (`left/right/top/bottom`) is set
to contain all of them with an ~8% margin, then expanded on whichever axis is needed to match
the canvas's aspect ratio (`w`/`h`) without distortion. This holds for any part size — a 5 mm
part and a 5 m part both fill the frame — and for `iso` as well as the axis-aligned presets.

## Determinism

- One `renderer.render(scene, camera)` call after load; no animation loop, no
  `requestAnimationFrame`, no time- or random-based state.
- Fixed background colour (`#e8e8e8`; orbit mode alone swaps to `#1c1a14` in a dark theme),
  fixed lighting (ambient + two directional lights, fixed positions), fixed canvas size via
  `w`/`h`.
- Feature edges drawn in near-black (`EdgesGeometry`, 30° threshold): faces sharing a normal
  shade identically, so without lines a boss on a plate vanishes from `top`. The threshold
  keeps real feature edges and drops the facet seams of tessellated curves.
- `renderer.setPixelRatio(1)` — output pixels do not depend on the host's device pixel ratio.
- `preserveDrawingBuffer: true` so a screenshot taken right after load reflects the rendered
  frame.

## Success / failure signals

**Do not read page-script globals (`window.*`, module-scoped variables) from outside the
page.** Patchright evaluates scripts in an isolated world; globals read back `undefined` even
when the page rendered correctly (plan §9.2.1 — the single highest-cost trap in this
integration). The page gives you two signals:

| Signal | On success | On failure |
|---|---|---|
| `document.body.dataset.state` (DOM attribute, readable structurally — e.g. Playwright's `get_attribute`) | `"rendered"` | `"error"` |
| Uncaught page exception (`page.on("pageerror")` / `console_errors`) | none | fires in Chromium; **not reliably observed through polyfetch in testing — see caveat below** |

On **any** load failure — missing `mesh` param, unknown `view` value, invalid canvas size,
a `section` the page rejects (§Section view),
`fetch()` rejection, non-2xx response, an STL that fails to parse, or a parsed geometry with
zero vertices or a non-finite bounding box — `index.html` sets
`document.body.dataset.state = "error"`, then throws from inside a `setTimeout` callback (not
a bare unhandled promise rejection — see the comment at the top of `index.html`'s `<script>`
for why) so Chromium treats it as a true, uncaught top-level exception.

**Caveat, confirmed empirically — `dataset.state` is the only signal this smoke test could
rely on; treat `pageerror`/`console_errors` as a bonus, not the primary signal.** Four isolated
test pages (a synchronous top-level throw in a classic `<script>`, the same in a
`<script type="module">`, an unhandled async rejection, and a bare `console.error()` call with
no throw at all) were all served and loaded via `polyfetch_scrape.render_session(...)` with
`page.on("console", ...)`/`page.on("pageerror", ...)` listeners attached before navigation
(matching `attach_capture` in polyfetch's own `_backends/patchright_backend.py`). **None of the
four produced a `console_errors` entry or a `pageerror` callback invocation**, even though
`document.body.dataset.state` was correctly observed every time. By contrast, a real
cross-origin CORS failure against this same viewer page *did* get captured in
`console_errors` earlier in this same testing session (two entries: the CORS policy message
and a `net::ERR_FAILED` resource-load message) — so capture is not globally broken, only for
page-script-originated console calls and exceptions. **Likely cause, partly confirmed at
source:** Patchright's README states it "avoids using Runtime.enable by executing Javascript in
(isolated) ExecutionContexts" and that "console functionality will not work in Patchright" —
which confirms the missing `console_errors`. The README does not mention exceptions or
`pageerror`; that uncaught exceptions are lost by the same no-`Runtime.enable` design is an
**inference**, consistent with the four-page test. Browser-generated messages (CORS/network
errors) evidently arrive by a different path, since they were captured. **Wave 2 should still re-verify with its own `browser.py`/
`render.py` implementation** (plan §9.2.3's own rule: force a known failure and confirm the
listener catches it) before depending on `pageerror` as anything more than a bonus signal —
but do not expect it to fire for this page's own script errors while running on Patchright.
`dataset.state` plus screenshots are what this smoke test actually confirmed working.
**Screenshots remain the ground truth for "did it actually render"**; a clean `console_errors`
answers neither "did it load" nor "did it error" on its own.

## Consuming this page headlessly (read before wiring `browser.py`/`render.py`)

- **The page is asynchronous; navigation events fire before it has a verdict.** `main()` does
  `await fetch(...)` before setting `document.body.dataset.state`, so Chromium's `load` event
  (and a plain fixed-length wait) can both land *before* the attribute exists. **Wait for the
  attribute itself** — e.g. Playwright/Patchright `page.wait_for_selector('body[data-state]',
  timeout=...)` — then read it, rather than waiting for navigation and reading immediately.
- **`html, body` carry an explicit `height: 100%`, specifically so the default
  `wait_for_selector` resolves on the failure path too.** Playwright/Patchright's default wait
  state is `"visible"`, which requires a non-zero bounding box. Without the explicit height,
  `<body>` is zero-height on the failure path (no canvas is ever appended — `main()` returns
  from inside `fail()`'s `catch` before reaching renderer setup), so `wait_for_selector`
  silently waits out its full timeout even though `data-state="error"` is already set — a
  `state="attached"` wait resolves in well under a second against the same page, isolating the
  cause (confirmed by timing both in testing: `~0.1s` with the height fix vs. a full timeout
  without it). On the success path `body` already has non-zero height once the canvas is
  appended, so this was failure-path-only. If you ever see a `wait_for_selector` timeout
  against this page with no `data-state` read back, suspect this before suspecting a slow
  Chromium cold start (that is real too, but separate — see step 3 of the smoke test below).
- **A timeout with no attribute at all is itself a hard failure**, not a "still loading" state
  to retry — it means the module graph never finished (e.g. a vendor file 404, caught by
  `network_failures`/`console_errors`) and `main()` never even reached its own try/catch. This
  mirrors the estate's own "exit 0 but no output = FAIL" rule (plan §11, i3mega's slicer
  validator) applied to this page: no verdict is not a pass.
- **Match the browser viewport to `w`/`h`.** The canvas is laid out at the top-left of an
  otherwise-plain page; a screenshot taken at Chromium's default viewport (commonly larger than
  800x600) captures the canvas plus surrounding page background, not the render alone. Pass the
  same size as a viewport option (e.g. polyfetch's `--viewport 800x600` /
  `render_session(url, viewport=(800, 600))`) when requesting `?w=800&h=600` (or whatever size
  is used), so the screenshot *is* the render.
- **Do not treat `s.console_errors`/`pageerror` as the primary uncaught-JS signal** — see the
  caveat in "Success / failure signals" above. Browser-generated messages (failed resource
  loads, CORS policy violations) were reliably captured in testing; page-script `console.*()`
  calls and uncaught exceptions from *this page's own `<script type="module">`* were not, in
  any of four isolated test cases. `document.body.dataset.state` is the signal to depend on.

## Optional label

A small fixed-position overlay (`#label`, top-left) shows `view=<name>` and the bbox extents
in mm, for a human glancing at the screenshot. It carries no machine-readable state and is not
part of the contract above.

## Smoke-testing this page manually

No Python tests live in `tests/` for this page (that's wave 2's job, against
`browser.py`/`render.py`). To check it by hand:

1. Make a tiny binary STL (e.g. a cube) with Python's `struct` module, and a second, invalid
   STL (e.g. a file too short to hold a valid 84-byte binary-STL header) — write both
   somewhere outside the repo.
2. Serve the repo root (`python3 -m http.server <port> --bind 127.0.0.1`). If the mesh is
   served from a different origin/port (e.g. because it lives outside the repo), that plain
   server sends no `Access-Control-Allow-Origin` header, so the viewer's `fetch()` is blocked
   by CORS — serve the mesh from the same origin, or add a permissive CORS header to whatever
   serves it.
3. Load `http://127.0.0.1:<port>/viewer/index.html?mesh=<url>&view=<name>` for each of
   `front`, `iso`, `top`, `right` against the good STL with the browser viewport matched to
   `w`/`h` — wait generously for `body[data-state]` (not a fixed short timeout or the `load`
   event — first-run/cold-start Chromium latency was observed to take several seconds in
   testing), then confirm a filled, centred render and `document.body.dataset.state ===
   "rendered"`.
4. Load the same URL against the invalid STL — confirm `document.body.dataset.state ===
   "error"`. Do not rely on `console_errors`/`pageerror` firing — see the caveat above.

`../polyfetch-scrape` (its `USING.md`, `render_session`) is the substrate wave 2 uses to do
this headlessly with screenshot capture and `pageerror`/`console`/`network` listeners already
wired up — but re-verify the `pageerror`/`console_errors` capture itself (see the caveat
above) rather than assuming it will fire for this page's own errors.
