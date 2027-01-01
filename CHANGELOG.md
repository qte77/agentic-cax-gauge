# Changelog

Format based on [Keep a Changelog](https://keepachangelog.com/), [Semantic Versioning](https://semver.org/).

<!-- scriv-insert-here -->

## [Unreleased]

### Added

- **A nasa/T2S case reader, `bench/t2s_checks.py` (plan 010 row A; draft until the owner gives G0).**
  Reads a T2S `problem.json` (schema 0.57 only, strict types; an unknown or missing version, a
  missing field it reads, or an unknown key in a block T2S closes is refused, exit 2). It
  reports every plan 010 row as `SKIP` with its reason, beside the note that passing these
  checks does not mean the design passes the challenge. The verdict is `review`, never green.
  Nothing is measured yet; CI tests it on hand-written cases, and no T2S file is committed.
- **CADGenBench re-read in landscape decisions §6 (owner, 2026-12-31).** A dated note pinned to
  its README: STEP entries scored server-side against private ground truth; adjacent (medium);
  only its validity gate carries over to the T2S adapter plan. The nasa/T2S entry now links
  the two READMEs its provenance sentence rests on. Changes no check.
- **Plan 010, a T2S adapter (proposed; owner, 2026-12-31: "Plan a T2S adapter").** A plan only:
  read a nasa/T2S bracket case and a candidate STEP, check mass, keep-outs (paired with fastener
  connection) and hole depth, report strength and first mode as `SKIP`, render the keep-outs
  beside the part. Nothing is built until the owner approves it. Changes no check.
- **nasa/T2S in the landscape decisions (owner, 2026-12-31).** NASA's Text-to-Structure Design
  Challenge (18 spacecraft bracket cases, read at source at v0.57) gets a §3.2 entry, an
  entry-index row and a decision-bearing row: adjacent (low), outside support for the premise,
  and the owner's decision to draft questions and plan an adapter. Changes no check.
- **A landscape page on Pages, built by `make landscape` (#242, plan 009 row L).**
  `site/landscape/index.html` shows the decision file's entry index and decision-bearing entries,
  cells copied as written, as a map and not a verdict on any tool. Built with the standard library
  only, the same bytes on every run, and pinned by `tests/test_landscape_page.py`. The site index
  links it, and the site and graph pages stop calling the entries "the research notes".
- **Plan 009: clarify the public docs and put the landscape on Pages (owner, 2026-12-29;
  #238).** A handoff, a code and file map, and four worker briefs: a landscape page built
  from the entry index, the site wording, a README reshaped after the ai-agents-research
  README, the decision file's opening, and machine paths out of the docs. Changes no check.
- **`--intent` and `--section` in `caxgauge check` (#17).** `--intent FILE` lists the features
  the design claims the part has in a table captioned "Claimed by the design, not checked";
  `report.json` gets an `intent` key. `--section AXIS[@OFFSET]` renders one more image, the
  part cut by one plane. Both are optional and off by default, neither is a check, and without
  them the report has no new key, table or image. When the render runs, a section that was asked
  for and is not captured fails it; with `--no-render` or no polyfetch the render is `SKIP` and the
  section is not checked at all. The pipette-mount sample now has the table and a cut at z = 38.5,
  the ejector cutout's height. The owner looked at that sample and says the ejector cutout that
  removes nothing inside the bore shows in both views (plan 007 gate G1, #214): the owner's
  reading of one sample, not a check.

- **CAE reference refreshed (plan 008 row 3).** `docs/reference/cae.md` gets:
  - current releases of six open solvers and solver bindings, read at their repositories;
  - five CAE MCP servers for open solvers in the §5 table, and a note on one more that offers
    a pass/fail answer;
  - vendor MCP servers for STAR-CCM+, SimScale and COMSOL (new in version 2027, released
    2026-12-16), and Ansys' shared pyansys-common-mcp base;
  - four 2026 papers on agents driving solvers, two of them on runs that finish with the
    wrong physics;
  - FoamGPT's figure resolved in part, and PDE-Agents' corrected.

  Releases of Gmsh, CalculiX, OpenFOAM and code_aster were not read and are not cited. Rank:
  adjacent (low); a solver still never gates, and nothing changes for this project.

- **More CAD benchmarks in the reference (plan 008 row 6).** `docs/reference/benchmarking.md`
  §2 has a table of eight 2026 CAD generation, editing and verification benchmarks. For each it
  gives what the benchmark measures, who decides the score, its size and its licence. Three of
  them let a vision-language model decide part of the score, which this project rules out.
  Rank: adjacent (low); nothing changes for this project.

- **BIM vendors in the vendor AI reference (plan 008 row 2).** `docs/reference/vendor-ai.md`
  gets sections on Bentley, the Nemetschek brands (Archicad, Allplan, Vectorworks, Solibri) and
  Trimble (SketchUp, Tekla), read on vendor pages on 2026-12-26. It also adds Autodesk's
  Inventor MCP Server, Siemens' Teamcenter Product Cost Management MCP server and PTC's
  Onshape agents and MCP servers, and fixes moved links.
  Several now let outside agents into their tools over MCP, some as previews or betas. None of the pages read shows
  an independent check of what the agent wrote. Nothing changes for this project.

- **BIM landscape refreshed (plan 008 row 5).** `docs/reference/landscape-bim.md` gets:
  - the release status of the IFC toolchain (Bonsai and IfcOpenShell 0.9.0post1, ifc-lite, IDS);
  - three Blender + Bonsai MCP bridges, MutinyBIM and flinker ifc-mcp;
  - the buildingSMART Validation Service at v1.0.7.1;
  - a dated line for the Moving Atoms post of 2026-12-25.

  The new entries rank adjacent (low), and nothing changes for this project. `make graph` leaves
  `site/graph/` unchanged.

- **Adjacent landscape re-swept (plan 008 row 4).** `docs/reference/landscape-adjacent.md` gets:
  - four agent skills that check geometry, found through GitHub and web search leads during a
    re-sweep of the skill marketplaces, with a record of what was searched and what was not
    read;
  - the Revit 2027 MCP wording settled from Autodesk's help: the server has three
    configurations, and only one of them is read-only;
  - current frontmatter dates.

  Everything new ranks adjacent (low). Two of the skills come close to this project's rule that
  a passing check is not proof; no decision changes. `make graph` leaves `site/graph/`
  unchanged.

- **BIM landscape: scan-to-BIM claims checked, world models and splats re-tested (owner,
  2026-12-27).** `docs/reference/landscape-bim.md` re-checks Moving Atoms at source (team
  review behind the AI, one published accuracy figure, page counts that disagree, no
  independent test) and adds S2Bench, ClearEdge3D Verity and FormFaber. It updates the
  world-model note (still no CAD or BIM checking use found; no longer only robotics; links the
  ai-agents-research hub's survey) and adds a Gaussian-splatting line. Index rows and three glossary
  terms are added. Everything ranks adjacent (low); no plan decision changes.

- **Landscape refresh: GUI automation re-read, two adjacent leads (owner, 2026-12-27).**
  `docs/reference/landscape.md` §3.6 was re-read at each source. The Claude computer-use row
  loses its OSWorld figure, which the cited page doesn't give. The OpenAI row marks its
  ChatGPT agent date as not re-checked. UI-TARS-2 loses "screenshot-only" and OmniParser
  "no DOM", which their pages don't say. Agent S3's row notes the repo's newer Agent S4, a
  sentence points to CLI-Anything as a code route into FreeCAD, and the index rows carry
  the re-read date. `landscape-adjacent.md` §3.2 adds blender-anything
  and CLI-Anything, both adjacent (low), as leads from ai-agents-research. No plan decision
  changes.

- **Allplan corrected, and a link to the agent-integration table (owner, 2026-12-27).**
  `docs/reference/vendor-ai.md` said Allplan's AI Center help lists two MCP servers; read
  again on 2026-12-27, the page lists one, Workflow Builder, under its MCP Servers heading,
  with Feature Builder under its own. The file now also links to the ai-agents-research table
  of vendor MCP servers as agent integrations, which links back here.

- **`docs/GLOSSARY.md` (owner, 2026-12-27).** The project's terms (preflight, render, the
  three verdicts, `SKIP`, bounds and two-sided windows, the report aids, the benchmark and plan
  vocabulary, IFC, IDS, MCP), one line each in our own words, each linked to the document
  that owns it. Listed in the docs map.

- **Bonsai's own pages cited (owner, 2026-12-27).** `docs/reference/landscape-bim.md` §3.7
  adds an adjacent (low) note citing bonsaibim.org, its IFC class search, the Blender
  extension page and the IfcOpenShell Bonsai docs: Bonsai is now three apps, and the extension
  page marks Blender 5.1 and above as unsupported. `landscape.md` gets an index row. Nothing
  changes for this project.

- **CAE solver releases read at source (plan 008 follow-up, owner OK 2026-12-26).**
  `docs/reference/cae.md` §2 replaces its "not read at source" note with the current
  releases of Gmsh (5.0.0), CalculiX (2.24, undated), OpenFOAM (Foundation 14, Keysight
  OpenCFD v2606) and code_aster (GitLab `stable` and `testing` tags), each linked to the
  project's own page. Nothing changes for this project.

- **Landscape hub refreshed (plan 008 row 7).** `docs/reference/landscape.md` gets:
  - the Entry index rows for the new entries from rows 4 and 5, the Siemens Designcenter MCP
    server, and a §3.5 pointer to the vendor and CAE agent tooling now in `vendor-ai.md`
    (Bentley, Nemetschek, Trimble) and `cae.md` (CalculiX, OpenFOAM, COMSOL and others), to
    `cae.md`'s Gmsh and CalculiX starting point, and to EPLAN in §3.2;
  - §3.5's Revit 2027 wording matched to Autodesk's help, as settled in row 4;
  - GitHub figures for §3.3-§3.5 read on 2026-12-26, including two renamed repositories;
  - §3.0 pointing to the new sweep record.

  §3.6 (GUI automation) was not re-read and is carried to the next refresh. Nothing new ranks
  high (owner, 2026-12-26), and nothing changes for this project. `make graph` rebuilds
  `site/graph/`. This closes plan 008's seven rows.

- **Plan 008: refreshing the reference landscape (owner, 2026-12-26).**
  `docs/plans/008-landscape-refresh.md` plans one topic PR per reference doc: BIM vendors in
  `vendor-ai.md`, `cae.md`, a marketplace re-sweep in `landscape-adjacent.md`,
  `landscape-bim.md`, `benchmarking.md`, then the `landscape.md` hub, index and graph. It changes
  docs only, adds no check, and every new claim is read at source. PR 1 (#216) updated
  `rendering-libraries.md`: it said the section view was not built, and it gave old page sizes.

- **EPLAN in the landscape (owner lead, 2026-12-24).** `docs/reference/landscape-adjacent.md`
  §3.2 has an entry on EPLAN's download and app pages, its file formats (we found no
  published spec for the native files; there is an `.epj` XML export), its command line and
  API, and community MCP servers. It also covers QElectroTech, an open-source alternative
  with XML files whose unreleased main branch adds an MCP server and an EPLAN import. Rank:
  adjacent (low); nothing changes for this project. The entry index in `landscape.md` has a
  row for it.

- **Plan 007: building the two views (#17).** `docs/plans/007-views.md` plans `--intent` (the
  design's claimed features, listed beside the renders) and `--section` (a cut through the
  part). Both are optional and off by default, and neither is a check. The plan opens with a
  handoff and a code map; two workers build in parallel worktrees, then one wires the CLI.
  Nothing is built yet.
- **The M3 decision rule is applied (#17, #206).** From the owner's answers only:
  `found_by` counts 7 render and 1 source, so the render stays the primary gate. Every part says
  an intent view and a section view would help. The owner says the one defect found from the
  source, `pipette_mount`'s ejector cutout, would have shown in both. Under `bench/rubric.md`
  the outcome is to build both views, optional and hidden by default; plan 001's VIEWS row
  records it, and plan 006 is done. Neither view is built yet.
- **M3 answers for parts 12-16 (#17; #201, #203-#205).** `bench/m3-review.csv`
  has the owner's answers from 2026-12-24, and all 16 parts are now recorded. `pipette_mount`
  is no, with five defects: the four from the owner's 2026-11-11 review, now coded, plus a blind
  bore (two mechanism, one load-path, one interface, one phantom-feature). One was found from
  the source and four from the render; the owner kept that count as recorded.
  `tool_cone_gripper`, `tool_cone_pipette`, `tool_cone_robot` and `tool_dock` are yes. For
  `tool_cone_robot` the owner kept yes after an advisory VLM read said no: the cone cut passes
  through the plate and removes the M3 and dowel holes, and the mesh agrees. All five rows say
  an intent view and a section view would help.
- **M3 answers for parts 4-11 (#17; #189, #192, #193, #196-#199).** `bench/m3-review.csv` has
  the owner's answers from 2026-12-20 and 2026-12-22, for parts 4-8 after the lead's advisory
  look. `dpette_handle` and `dpette_ejector_lever` are unsure with no defect recorded.
  `dpette_multi_handle`, `dpette_tip_release`, `plate_holder`, `tip_rack_holder` and
  `gripper_tips` are yes. `tip_ejection_post` is no, with two load-path defects and one
  dimension defect, all found from the render. All eight rows say an intent view and a section
  view (plan 001 VIEWS, not built) would help. After part 4 the owner chose to continue past the
  rubric's stop rule (gate G1, plan 006). Parts 12-16 are open.
- **The 16 M3 reports have the 3D orbit (owner 2026-12-20).** `bench/m3-so101.sh` passes
  `--orbit`, `.gitignore` re-includes `site/m3/*/mesh.stl`, and the reports were rebuilt from
  so101 `6ca9ba0` (same inputs as `fab9acc`). Verdicts and PNGs are as before; the
  pages now carry the brand theme, and each `report.json` gains `mesh_sha256`. A test requires
  an orbit in every `site/m3/*/report.html`, and `make release_smoke` loads one of them.
- **The landscape graph page has a text list (owner 2026-12-19).** Below the canvas, every
  section and entry sits in a plain HTML list grouped by section, with the sections each one
  mentions, built from the same `doc-graph.json`, for screen readers and phones. `make
  release_smoke` fails when a node of the JSON is missing from the list.
- **The landscape graph page is readable (owner 2026-12-19).** Section labels on the canvas
  keep a 14 px size on screen at any zoom and viewport (they were about 6 px after the first fit),
  now showing the section number; the legend names each section next to its number, taken from
  the data. `make release_smoke` fails on graph labels under 12 px, at first and after zooming
  out, or a legend entry that is only a number.
- **Rendering-libraries reference (docs).** `docs/reference/rendering-libraries.md` records what the orbit viewer and the docs graph ship (three.js r186, vis-network 9.1.6), licences and latest releases read 2026-12-19, and why the alternatives were kept or dropped.
- **The upstream watch comments its news (WATCH, owner 2026-12-19).** A run with news still
  rewrites the report issue's body, which holds the state, and now also posts one comment
  with that run's news (`--comment`), which reaches the issue's subscribers and keeps a history. A
  run without news posts nothing. A newly filed issue gets no comment, its body being the
  news. The first live comment came from the scheduled run on 2026-12-21.
- **First owner answers in the M3 review, and an advisory lead check (#17, #181).**
  `bench/m3-review.csv` has the owner's 2026-12-19 answers for `dpette_multi_cradle` (not
  checked), `dpette_single_cradle` and `dpette_cam_arm` (both unsure, no defect seen).
  `bench/m3-lead-check.md` compares source, mesh and renders for the 13 parts after them. It is
  not a verdict and stays out of the counts in `bench/rubric.md`.

- **The checked mesh's SHA-256 in the report (plan 001 HASH).** `report.json` has
  `mesh_sha256` and `report.html` shows it beside the mesh name, labelled as file identity, not a
  correctness claim. It is `null` ("not available") when the mesh path is not a file.

- **A landscape graph page (plan 005 G1b).** `site/graph/index.html` draws `doc-graph.json`
  (entries as small dots, sections as large ones, `§3.x` mentions as dashed lines) with vis-network
  9.1.6 vendored under `site/graph/vendor/` (Apache-2.0 or MIT; header kept; no CDN). It follows
  the EyeRest tokens and `prefers-color-scheme: dark`, has per-section filters and a details
  panel, and is linked from `site/index.html` and smoked on the device presets (`PAGES`).
- **`caxgauge check --orbit`: an interactive orbit in the report (plan §5 ORBIT).** Copies the
  packaged viewer and the mesh beside `report.html` and embeds the viewer in an `<iframe>`,
  labelled as an aid; it shows no verdict and no check results, and the four PNGs, the verdict
  and `report.json` are unchanged. Off by default, because the viewer is 2.1 MB. The viewer
  gets an `?orbit=1` mode (drag to rotate about Z, wheel or pinch to zoom, double-click to
  reset; own pointer code, no extra vendored file; renders on interaction only). The embed
  needs HTTP: from `file://` the report says it shows the four views only. Its CSS is
  `_ORBIT_STYLE`. `make site` passes `--orbit`; `release_smoke` now requires one drawn orbit
  on the so101 report and counts an orbit frame as a tap target. It draws in Chromium on 7
  presets (`make release_smoke`), on the so101 sample only (the other three are not smoked);
  drag, zoom and touch scrolling are not covered by a test.
- **A weekly upstream release watch (plan §5 WATCH, #150).** `scripts/upstream_watch.py`
  (stdlib only) reads the newest release tag, the licence field, the licence file's path and
  git SHA, the archived flag and the canonical name of build123d, OCP, CadQuery, trimesh and
  IfcOpenShell, and compares them with the last run. `.github/workflows/upstream-watch.yml`
  runs it Mondays 09:23 UTC and on `workflow_dispatch`, keeps one issue (state in a hidden
  block of its body, read only from an issue the workflow filed), and fails on any exit code
  other than 0 (nothing new) and 1 (news). IfcOpenShell's tag is chosen by the prefix
  `ifcopenshell-python-`. A value with unexpected characters skips that source with a
  `::warning::` and keeps its old state; a removed licence file and a repo that is gone (404)
  are news, not skips; releases that are drafts or prereleases are never chosen, and
  redirects away from `api.github.com` are refused. No AI model. Two manual runs on
  2026-12-19: the first filed issue #173 with the baseline, the second found nothing new.
- **Graph data build (plan 005 row G1a).** `make graph` runs `scripts/build_doc_graph.py`, which reads the landscape docs' Entry index and writes `site/graph/doc-graph.json`: one node per index row (section, date and rank verbatim) and per section 3.1-3.8, entry-to-section edges, and section-to-section edges weighted by the count of `§3.x` mentions outside table rows. A test fails when the committed JSON differs from a fresh build, so rerun `make graph` after editing the landscape docs.
- **Brand tokens and dark mode (plan §5 THEME).** `report.html` inlines the brand kit's
  `eyerest.css` (qte77/qte77 `brand/ui-kit`, kit version 0.5.0, last changed in `9cbdfa6`),
  copied unedited into `src/caxgauge/brand/` with its SHA-256 recorded in `kit.json`;
  `site/index.html` loads it through `site/eyerest.css`, a symlink to that copy. A test fails if
  the copy's SHA-256 differs from the record or the link points elsewhere. `report.py`'s `_STYLE` and the index now read
  background, text, border and link colours from the kit's tokens and follow
  `prefers-color-scheme`. The status chips (`fail`, `review`, `preflight-only`) stay this
  repo's colours, each with its own text colour and a dark variant; a test pins each pair at
  4.5:1 or better in both schemes. The Pages index ships Inter 4.1 (SIL OFL) from
  `site/fonts/` with `@font-face` rules; `report.html` keeps the system font, so the wheel
  gains the kit CSS only. No third-party request on load. The reports under `site/m3/` and
  `site/bench/` keep the light style, since `make site` does not rebuild them. New weekly
  workflow `brand-kit-check.yml` (cron `41 9 * * 1`, `contents: read` and `issues: write`),
  logic in `scripts/brand_kit_check.py`: exit 0 nothing new, 1 newer version or changed bytes
  with a report (one `brand-kit` issue, edited in place while open), anything else fails the
  run. It has not run yet. After ORBIT merged (#171), the orbit embed's `_ORBIT_STYLE` reads the
  kit's `--border` and `--surface` tokens, so it follows both dark mechanisms; the viewer inside
  the iframe and the four render PNGs stay light, since they are not CSS. `make site`
  regenerated the four `report.html` files under `site/` (no PNG or `report.json` changed);
  `make release_smoke` found nothing on 14 page loads, which is necessary, not sufficient.
  Dark and light screenshots of one report and the index, on desktop and a phone preset, were
  taken; the lead session looked at the four dark ones (report and index, desktop and phone) and
  found them readable. The render boxes and the orbit stay light, as the viewer and the PNGs are
  not CSS. On a phone the source block scrolls sideways and the index's run-number links wrap
  unevenly but stay readable. That was a look by eye, not a test, and the Pages site is not
  deployed.
- **The IFC extractor and its `bench/run.sh` wiring (plan §5 BENCH-MEP, PR B).**
  `bench/ifc_facts.py` measures an IFC model into the facts `bench/ifc_checks.py` decides, in
  millimetres whatever the file's unit: elements with their systems and body centres, ports,
  connections, and clashes between distribution elements and walls. Touching a wall, a body
  or one item of it buried in a wall, and a body enclosing a wall count as clashes; an element
  without a body leaves the clash test at zero pairs, so `no_clash` fails rather than passing
  untested. Ports nested in a type object are left out. `bench/run.sh` now decides every
  run's IFC-level bounds (`ifc_checks.json`), measuring into a directory made after the agent
  exits so no file the agent leaves in its work directory can stand in for the facts: a failed bound turns `review`
  or `preflight-only` into `fail`, and a brief that declares bounds fails them all when there
  are no facts, whatever the tool. `bim-09` now allows no opening in the wall and starts its
  path-length window at 3600 mm, just under the shortest route round the wall's end (about
  3666 mm), so a straight run through a hole fails. `bench/rescore.sh` decides them again from the saved facts,
  so a re-score keeps an IFC failure. New `make test_ifc` (marker `ifc`, local only, borrows
  `ifcopenshell==0.9.0.post1`): reference models of `bim-05`…`bim-09` meet every declared
  bound in millimetres and in metres with identical facts; a pipe through a solid wall
  clashes, one through an opening does not, touching clashes and a 0.5 mm gap does not; each
  brief's system types are read from the installed IFC4 schema. The test models are built with
  IfcOpenShell, the library the extractor reads them with, so they are not independent
  controls. Nothing has run.
- **Plumbing and wiring briefs with their IFC-level classifier (plan §5 BENCH-MEP, PR A).**
  Briefs `bim-05` cold-water pipe with an elbow, `bim-06` drain laid to a fall, `bim-07`
  junction box feeding two outlets by conduit, `bim-08` wall with a pipe and a conduit through
  its openings, and `bim-09` routing a pipe around a wall (constraints only, not the path).
  Their IFC-level bounds sit in front matter: element counts, system membership, ports, open
  ports, connected networks, joint gaps, end points, fall and height windows, path length,
  and no clash with walls. `bench/ifc_checks.py` decides them in pure Python from a facts
  JSON (schema in its docstring), so CI tests every rule with hand-written facts: a reference
  model per brief, a known-bad model per bound, and missing, empty or broken facts failing
  every declared bound. An unknown or malformed bound is an error, never a `SKIP`. Envelope
  only for the mesh check: thin pipes get no volume band, so volume reports `SKIP`. The facts
  extractor and the `bench/run.sh` wiring followed in PR B (above). Nothing has run.
- **`make release_smoke`**, run before a minor or major tag: loads `site/index.html` and a
  `--source` report on seven presets (desktop 1280×800; iPhone 13, Pixel 7 and iPad Mini, each
  portrait and landscape) through polyfetch's Chromium (`scripts/release_smoke.py`). It
  reports a page that didn't load, browser console errors and failed requests, horizontal
  overflow, an image that didn't load or a report without its four views, a standalone touch
  target under 44×44 CSS px on a touch preset (WCAG 2.2 SC 2.5.5; links inside text are
  exempt, as that criterion's Inline exception says) and a missing screenshot. Screenshots
  go to `reports/release-smoke/` for a human; no model judges. Exit 2 when polyfetch is
  absent, so an unrun check never reads as green. Blind spot: Patchright disables the
  Console API, so a page script's own `console.error` is not seen. The device-list matrix
  and the touch-target check are ideas from
  [mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers), written here
  in our own words; its LLM verdicts are not adopted.
- **Sample-site tap targets:** the index's part and run links were 20 px tall (run links
  9×20 px) on phones; they are now at least 44×44 CSS px.
- **Known-bad benchmark controls** (owner 2026-11-22), modelled on failures in agent-CAD
  videos (landscape §3.8). Each expected result comes from the brief's closed form:
  - brief 10 with half its holes fails the volume band
  - brief 16's 80 mm bracket handed in for brief 17's 100 mm one fails the volume band
  - bim-02's wall with its door opening dropped fails the volume band
  - brief 03 with no holes passes preflight (the holes are inside the ±2 % band), so it is
    asserted as a blind spot the render covers
  Two build123d-made STL fixtures (`wall_bracket_80.stl`, `hole_grid_half_density.stl`);
  the bracket is also a fourth known-good part, for brief 16.
- **Benchmark briefs 16–18** from The Stack Underflow's Apache-2.0 labs, rewritten in our own
  words and credited in each brief with a commit-pinned link:
  - 16 and 17: an L-shaped wall bracket at 80 mm and 100 mm wide, with the holes centred.
    This is a "change one number" pair.
  - 18: a cable clip for a 6 mm cable, whose closed form needs a circular segment.
  The band test's evaluator now also allows `asin(x)`, and nothing else. The clip's formula
  gives 2095.3 mm³, matching the lab's FreeCAD measurement of 2095.31 mm³.
- **M3 sheet pre-staged for the owner's sitting:** `bench/m3-review.csv` gains a `found_by`
  column (`preflight`, `render` or `source`, per defect) and is ordered by source file.
  `bench/rubric.md` adds a default decision rule, set before the sitting: if `source` found
  more defects than `render`, the render-first claim is reopened before any new view is
  built.
- **`bench/provenance.py`** also records build123d's OCCT binding (OCP) version, and says that
  versions come from the same unpinned `uv` resolution as the run.
- **Per-run provenance (`bench/provenance.py`, BENCH-3 item 5)**: `bench/run.sh` writes each
  run's `provenance.json`: the harness commit and whether the tree was dirty, the brief's
  SHA-256, the tool version and the Claude Code version. The `runs.tsv` columns are unchanged.
  The 30 pilot runs predate it.
- **Band-recompute test (`tests/test_bench_bands.py`, BENCH-3 item 1)**: each bounded brief
  now declares its exact `volume:` as an arithmetic expression in the hidden front matter. The
  test evaluates it (numbers, operators and `pi` only), checks that the `Bounds:` prose states
  the same number, that the band contains it, and that the band edges match the stated
  tolerance where the brief states it exactly.
- **Review rubric (`bench/rubric.md`)**: one fixed rubric for the benchmark labels and the M3
  defect table, to be fixed before anyone labels. The verdict is `yes`, `no` or `unsure`
  (when the views can't settle it). Reason codes: `phantom-feature`, `mechanism`,
  `load-path` and `interface`, from the pipette mount's four defects, plus `dimension`,
  `printability` and `other`. `bench/blind.py` accepts `unsure`.
- **Control parts for the benchmark briefs (`tests/test_bench_controls.py`, BENCH-3 item 2)**:
  parts made from `trimesh` primitives, never by a contestant tool, checked against every
  brief's bounds in CI. An empty part fails. A box filling the envelope fails the volume
  band, except on the two cuboid BIM briefs, where it is a correct answer. A slab with the
  right volume passes preflight, which is the shape blind spot the render must cover.
  Independent known-good parts for the box, cylinder and plate-with-boss land inside their
  bands.

### Documentation

- **Two corrections (#244).** The README's Why no longer says BLINK's 51.3% is on 3D spatial
  tasks: it is GPT-4V's average over BLINK's 14 basic perception tasks, against 38.1% for random
  guessing, now cited by link. CONTRIBUTING's emergency fallback type-checks `src` and `scripts`,
  as `make type` does.
- **A shorter root README (#243, plan 009 row R).** Badges for Pages and the current status,
  a bulleted What, a two-line Status that points to plan 001's Handoff, and a Site line with the
  index, graph and landscape pages; "Where it's going" is gone and Why is shorter. The switch and
  env tables are unchanged. `docs/README.md` opens with a pointer to the Handoff. Plan 009 is done.
- **No machine paths in the plans (#241, plan 009 row S).** Plans 001 and 004-008 name worktrees
  and sibling checkouts in neutral words ("a scratch directory outside the repo", "the checkout
  next to this repo") instead of one machine's paths; so do a comment in `bench/run.sh` and the
  docstring of `src/caxgauge/verify/render.py`. Facts, dates and instructions are unchanged;
  `/tmp` paths that a script or the Fly image uses stay.
- **The decision file opens with what it is (#240, plan 009 row D).** `docs/landscape-decisions.md`
  now starts by saying it holds this project's decisions on the CAx landscape, with the research
  in ai-agents-research, and how to read a rank; the move's history is in a closing Provenance
  section. §1-§7 and the entry index are unchanged.
- **Plan 005 is ready to run in parallel (owner 2026-12-18).** The handoff now covers worktrees
  under `/tmp`, tested with `make validate`, `make release_smoke` and `make site`; the guided M3
  review; and a second wave with the graph page and the upstream watch. The source map is
  refreshed. Plan 001 gains row WATCH (#150, upstream releases and licences only).
- **Benchmarking: three papers where passing the visible checks was not enough, 2026-12-18.**
  CADAgentBench, CAE-Bench and PySWBench in `benchmarking.md` §2; four more papers dropped
  with a reason in `landscape.md` §3.0. No plan change.
- **Landscape: the owner's screenshot inbox and the LEAP71 account, 2026-12-18.**
  `benchmarking.md` gains Physical-Engineering's Last Exam, a repeat-run test of CAD agents,
  and two projects that test their checkers with broken parts. The LEAP71 entry gains four
  more faults in LEAP71's own measuring, shell and import code. Also new:
  USDCraft v2, the Forgis and Duygun posts, and updates on Solvaix, Moving Atoms, Siemens'
  MCP server and Mistral's crash model. Settles the leads of #158.
- `CONTRIBUTING.md` documents the `--seed` flag of `bench/blind.py make`; plan 001 no longer
  lists the removed `CLAUDE.md`.
- **Landscape: leads from issues #151, #153, #158 and #159, read at source 2026-12-18.**
  CADGenBench, the closest published relative of this gauge's checks, in `benchmarking.md`;
  Siemens' Validation Agent, which narrows the "no vendor checks its AI's output" claim, in
  `vendor-ai.md`; OpenAI's Mazda case, the PyAnsys and MATLAB MCP servers and two surrogates
  in `cae.md`; Sculta, HappyCAD, Moving Atoms, Gradon and Awesome-AECO in the landscape.
- `bench/fly/README.md` lists the environment variables `launch.sh` reads (`BENCH_APP`,
  `BENCH_REGION`, `BENCH_MAX_WAIT`, `BENCH_TMP`), and says that `BENCH_APP` must match
  `fly.toml` and that no `BENCH_*` variable reaches the Machine.
- Landscape §3.2: removed the link to `drawing-agent.com` (owner 2026-12-06). The site
  refused connections from the CI link check on 2026-12-06; the entry and its text stay.
- Plan 005 (#152, owner 2026-12-06): an entry-level graph of the landscape docs. The data
  build (G1a) is ready now and the page (G1b) waits on THEME, whose kit gate the owner cleared
  the same day (latest kit, 0.5.0). The plan has a code, file and
  source map, and worker briefs for running G1a, ORBIT and THEME in parallel
  worktrees. Its approval reverses plan 004's "no graph" note for the graph only. Plan 001's
  handoff now says that kit PR qte77/qte77#242 merged on 2026-11-26.
- Plan §5 row **THEME** (owner 2026-11-25): brand tokens and dark mode for `report.html` and
  the Pages index from an unedited committed copy of the brand kit's `eyerest.css`; waits for
  the kit PR. Status colours, the viewer and the render PNGs are unchanged.
- Plan §5 row **ORBIT** (owner 2026-11-25): an interactive orbit in the published report
  beside the four static renders, which stay the primary gate; offline, no CDN.
- `CONTRIBUTING.md`: `make check_links` now says it checks `#section` anchors (#135), and
  names the fast offline run.
- **Landscape §3.2: an ECAD file-format post (owner lead, 2026-11-25, ranked adjacent (low)).**
  A LinkedIn post argues that an LLM can work on KiCad's plain-text files but not on Altium's
  binaries. Checked at the vendors' own pages: KiCad's text format is confirmed, Altium's
  recommended save formats are binary, and Altium's AI agents found so far are in requirements, not
  schematic or layout (not proven absent). It changes no plan decision.
- **Landscape entry index (plan 004, item B):** `reference/landscape.md` §3 now opens with a
  table of 105 named entries (§3.1–§3.8): entry, section link, date added or read at source,
  and rank. Each date and rank is copied from the entry's own wording; "not stated" where the
  entry gives none.
- **`reference/landscape.md` split by topic (plan 004, item A):** §3.2 (adjacent projects), §3.7
  (BIM) and §3.8 (videos, transcripts and model repositories) moved word for word to
  `landscape-adjacent.md`, `landscape-bim.md` and `landscape-videos.md`. The hub keeps each
  heading with a one-line pointer, so existing `§3.x` references and anchors still resolve.
  Three inbound anchor links now point at the new files; `docs/README.md` lists them.
- **Plan 004 (owner 2026-11-24/25):** a short docs arc to split `reference/landscape.md` by
  topic, add an entry index and fold in an ECAD lead, with its own handoff and file map.
  `docs/README.md` lists it and no longer carries a stale doc count.
- **Rule `.claude/rules/session-tool-text.md`** (promoted from `AGENT_LEARNINGS.md` after
  five occurrences): the Claude Docs block in the session setup is not a page's text, so it
  is not reported against a site. The same or similar text inside a tool result is still an
  injection: reported, checked at the raw page, never followed.
- **Plan row BENCH-MEP (owner 2026-11-24):** the BIM track grows to plumbing and wiring:
  five briefs, the last a routing brief; IFC-level checks in `bench/` with an absent bound
  reporting `SKIP`; no empty pass. Planned, not built; runs wait for the labels and Fly.
- **Landscape §3.2: Leo AI re-read at source (owner lead, 2026-11-24, ranked adjacent
  (low)).** A closed mechanical-engineering agent. Its new "Simulation Agent" posts name no
  solver and no validation, while its FAQ still says it runs no FEA; its "96%" is a customer
  quote with no method. Its own guide grades an AI solver against hand-solved problems and
  known-wrong results, which this repo already does, so nothing is adopted.
- **Landscape §3.2: matchline and Solvaix (owner leads, 2026-11-23, both ranked adjacent
  (low)).** matchline, a BSD-3 BIM/energy-model exporter, blocks a publish on any check it
  could not run (`not_checked`) and repairs only defects with one correct fix, with no model
  in the loop. Solvaix, an X account, posts AI building-services demos; in the one post read,
  the review pass is the same model checking itself and no method is linked. matchline's
  gate is the same idea as `SKIP`, never `PASS`, built independently, so plan §12 item 7 now
  leaves only the necessary-not-sufficient label unmatched.
- **Positioning claim scoped (plan §12 item 7, landscape "Honest read"):** "nobody else
  states" the honesty framing was too broad. The Stack Underflow, a YouTube channel in
  landscape §3.8, independently concludes that a tool's "ok" is no evidence of the right part
  (paraphrased). Still not found elsewhere in the sweeps up to 2026-07-25: labelling passing
  checks necessary, not sufficient, and reporting unsupplied bounds as `SKIP`. Whether that
  channel labels its own checks this way was not checked.
- **Landscape §3.2: two owner leads (2026-11-23, both ranked adjacent (low)):** SOMA, a
  GPL-3.0 desktop app where an agent writes CadQuery and checks overhang, wall thickness and
  clearance (one-sided minimum), and looks at its own renders; and an MIT-funded interview
  study of agentic AI in engineering (arXiv:2604.09633). Neither changes a plan decision.
  SOMA's section tool is noted as prior art for row VIEWS. An ICE blog on AI agents was added
  and dropped the same day: its one idea is already ruled out here.
- **Landscape §3.2, PCB track (2026-11-23):** Autodesk moved its Fusion Electronics API page,
  which broke the link check. The new page no longer calls the API read-only: properties are
  writable, and scripts can run batches of Electronics commands. Whether the design-rule check
  is among them is not yet checked. The verdict is unchanged, since Fusion still has no Linux
  build.
- **Landscape: LEAP71 as a whole (2026-11-22, ranked adjacent (low)):** all 21 public repos
  listed, including the new Chondrite data store with schema compiler and `LEAP71.Semantics`
  typed-quantity markers. Our reading: a unit carried in the type is the structural fix for
  the unitless-`8` slip. PicoGK.Legacy's licence note corrected (Apache-2.0 file added
  2026-11-13).
- **Landscape §3.8 (2026-11-22):** the two videos without transcripts have captions turned
  off by the uploader (they had looked like timeouts). YouTube channel and uploads-playlist
  RSS feeds work without a login from this Codespace and from a GitHub-hosted runner, so
  new uploads can be tracked; a shared monitor workflow is tracked in qte77/.github#75.
- **Landscape §3.8: what 12 more agent-CAD video transcripts show** (via QuickTube,
  paraphrased; the transcripts aren't stored):
  - checking is mostly a screenshot and a human glance
  - wrong but plausible parts are caught by people: a half-density pattern, a dropped IFC
    slab, a wrong-side CAM pass
  - known-bad control candidates are recorded, not adopted
- **Focus recorded (owner 2026-11-22):** the plan's Positioning row now names the gap the
  16 reviewed agent-CAD videos leave: generation is shown, checking almost never is.
  Landscape §3.8 adds:
  - QuickTube as a transcript route that works from this host
  - what the two Stack Underflow transcripts show: "valid" and "okay" both hid wrong parts
  - a corrected licence note: non-commercial files stay out of the public Apache-2.0 repo,
    while local use is judged per source
- **Landscape §3.8 (2026-11-22, ranked adjacent (low)): videos, transcripts and model
  repositories.**
  - 16 agent-CAD YouTube videos, judged from title, description and chapters only, since
    YouTube blocks this host. Only The Stack Underflow's videos show the part being checked.
  - Transcript routes: the official API only serves videos you can edit; the open-source
    client is blocked from cloud IPs; hosted APIs take only the URL; media.ccc.de is open.
  - Model repositories, filtered by licence: Thingi10K (CC BY/CC0) is the cleanest; Fusion
    360 Gallery, ABC and DeepCAD aren't redistributable.
- **AutoCAD and Revit logs as evidence (landscape §3.7.2, 2026-11-15, ranked adjacent (low)):**
  - What each tool logs, with the documented gaps: no published `accoreconsole` exit codes,
    no Revit journal format, a Design Automation `success` that doesn't prove the output.
  - How to check DWG/DXF without AutoCAD: ezdxf (MIT), LibreDWG (GPL-3.0), the ODA File
    Converter (licence unverified).
  - The project's own rules applied: a log is advisory, exit 0 without output is FAIL, a
    log that wasn't produced is SKIP.
- **ArchLang (2026-11-15):** a landscape §3.7 entry ranked adjacent (low). It's an agent-written
  floor-plan DSL with deterministic checks. `benchmarking.md` §4 summarises its evaluation
  method: a versioned judge, a tool-versus-model tier split, infeasible briefs that catch
  constraint laundering, planted faults in CI, and a contamination canary. Ideas for here
  are recorded, not adopted.
- **M3 consumer decided (owner 2026-11-15): none for now.** so101 and i3mega stay archived.
  The M3 row keeps only the owner's review of the 16 parts, which decides VIEWS. Wiring a
  consumer moves to the plan's Outlook as ADOPT. The upstream alternative (an issue-first
  probe to `text-to-cad`, landscape §4) is documented there as UPSTREAM, not started. The
  Positioning row and §8 say so.
- **`docs/reference/benchmarking.md`**: what ABC, BetterBench, the construct-validity review,
  LiveCodeBench, HELM, the CAD benchmarks (Text2CAD, CAD-Recode, CADPrompt, CADTests) and
  Berkeley RDI's AgentBeats tutorial ask of a benchmark, and where `bench/` stands. The plan
  re-gates benchmark rounds 2 and BIM, and most of BENCH-3, behind the pilot labels.
- **`docs/reference/landscape.md`, 2026-11-14 additions:**
  - Anthropic's Claude for Manufacturing plugin goes in §3.5. Its `design-space-explore` skill
    makes Fusion variants and checks only that they regenerate, plus mass, volume and bounding
    box.
  - The MecAgent row in §3.2 is refreshed: SolidWorks only for now, no geometry checks described.
  - Constor goes in §3.7: PDF-based construction takeoffs, YC Fall 2026.
  - None of them changes a plan decision.
- **Cleanup after a second Fable review (2026-11-14):**
  - The landscape now ranks entries: adjacent ones are kept as "Rank: adjacent (low)". The
    Claude for Manufacturing paragraph no longer calls it the plan's target case, and the
    Constor line no longer generalises from one company.
  - `docs/reference/benchmarking.md` §3 is current.
  - The control and band tests' docstrings now match the code: the plate-with-boss fixture is
    build123d-made, known-good parts cover 3 of 18 briefs, and an unsourced figure is gone.
  - The plan's BENCH-3 row says what item 2 actually covers.
  - The plan has a new row, VIEWS, for `--intent` and a section view.

### Changed

- **The landscape page is about half as tall on a phone (#246).** Each row is now a compact
  card: the name first, its section at the right, the other cells below with their column
  names. About 23,000 → 11,100 px at 390 px wide; every cell still shows, and the desktop
  layout is unchanged.
- **`make check_links` also checks the site's HTML pages (#245).** lychee now reads
  `site/**/*.html` as well as the Markdown, anchors included, so a broken link in a site page
  fails the gate; `site/m3/` stays excluded. CI runs the same target.
- **CAx research moved to ai-agents-research (owner, 2026-12-27).** The six research files
  (`docs/reference/landscape.md`, `landscape-adjacent.md`, `landscape-bim.md`, `vendor-ai.md`,
  `engineering-ai-map.md`, `benchmarking.md`) now live in that repo's `docs/non-cc/cax/` and
  are one-line pointers here. This repo keeps its own decisions in the new
  `docs/landscape-decisions.md`: backend verdicts, overlap ratings, the mitigations adopted
  and rejected, the upstream contribution stance, and the 131-row entry index. `make graph`
  builds from that file and `docs/reference/landscape-videos.md`; the graph keeps all 131
  entries and drops 6 section-mention edges (142 to 136). `lychee.toml` drops the map's
  path exclusion and ten URL exclusions no file uses any more.

- **One copy of the brand stylesheet (CodeFactor).** `site/eyerest.css` is now a symlink to
  `src/caxgauge/brand/eyerest.css` instead of a byte-identical second copy; the Pages upload
  packs it as a regular file. Taking a newer kit means replacing one file. Two IFC test files
  also mark their `scripts/` imports with `# isort: split`, as the other tests do.
- `AGENTS.md` is the only agent instruction file: the `CLAUDE.md` file that imported it is removed. Claude Code
  loads `AGENTS.md` by itself from 2.1.277 on, and from 2.1.281 on in sessions with telemetry off
- `.claude/settings.json` sets `CLAUDE_CODE_AUTO_COMPACT_WINDOW` to `200000` instead of `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` `50`: the percentage applies to the auto-compact window, so with a 200K window set at user level the pair compacted at about 100K ([env vars](https://code.claude.com/docs/en/env-vars)).
- **Link check excludes one Autodesk news URL**, exact URL only
  (`adsknews.autodesk.com/en/news/upcoming-3d-generative-ai-foundation-models/`): CI's runner
  got 403 on it on two of three attempts on 2026-11-26, and a local lychee run confirmed it
  live (200) the same day.
- **Sample site regenerated with v0.3.0** (`make site`): all four reports gain the
  `preflight-only` style, the three fixture reports embed the current fixture script, the
  renders are byte-identical, and the index footer now says v0.3.0, not v0.2.1.
  `make release_smoke` found nothing on 14 page loads; a human still looks at the screenshots.
- **Link check also checks anchors** (`include_fragments = true` in `lychee.toml`): a link to
  a `#section` that no longer exists now fails. `https://docs.blender.org/api/current` is
  excluded, exact URL only, after CI's runner got 403 on it on four PRs; a local run confirmed
  it live on 2026-11-24.
- Claude Code `.claude/settings.json` sets `BASH_MAX_OUTPUT_LENGTH` to `15000` and
  `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` to `50` ([docs](https://code.claude.com/docs/en/env-vars))

### Fixed

- **The orbit canvas follows the page's dark theme (owner 2026-12-19).** In dark mode it stayed
  light grey. Orbit mode now wears `html[data-theme]` of the embedding page, else
  `prefers-color-scheme`, and follows a change while open; the render gate's pages stay light.
  The 20 committed site viewers (4 samples, 16 M3) are re-copied, and a test keeps them equal
  to the source.
- **The published orbits had no mesh (ORBIT, #171).** `.gitignore`'s `*.stl` kept each sample
  report's `mesh.stl` out of git, and Pages deploys the committed `site/` only, so the orbit on
  the live reports had nothing to load; the local smoke passed only because `make site` had
  just written the meshes. `site/*/mesh.stl` is now an exception and the four meshes are
  committed (byte copies of `make site`'s inputs, about 170 KB). `tests/test_site_orbit.py`
  fails when a report embeds an orbit whose mesh is missing or not committed.

## [0.3.0] - 2026-11-13

**M2 closed (#16):** the owner's review of the so101 pipette mount report — all checks green,
four design defects found by reading its design source beside the renders.

### Added

- **M3 review campaign (`bench/m3-so101.sh`)**: a report with renders and design source for
  every so101 part with an exported STL (16 of 20; four deferred parts have none), under
  `site/m3/`, and `bench/m3-review.csv` for the owner's per-part defects. No bounds are
  declared in so101, so bbox and volume are `SKIP`; the render is the gate.
- **Blind labelling for the benchmark pilot (`bench/blind.py`)**: the 30 runs' renders under
  random IDs with only the brief (no tool name, script or check results), a sheet to fill
  (`bench/labels-blind.csv`: accept yes/no, reject reason) and a key; `unblind` writes the
  answers into `bench/labels.csv`.
- **Sample reports on GitHub Pages (M2.6)**: `make site` renders the good box, the intended
  and feature-absorbed boss, and one real so101 part (no declared bounds, so bbox/volume
  `SKIP`) into a committed `site/`; `pages.yml` deploys it. The target checks Chromium first
  and refuses to write if a part gets an unexpected verdict.
- **Benchmark pilot (`bench/`)**: five briefs with bounds declared up front and
  `bench/run.sh`, which has `claude -p` write each brief in build123d and OpenSCAD and scores
  every output with `caxgauge check` (restricted tools, pinned model, per-run and total spend
  caps). Results under `site/bench/`; the human accept/reject labels go in
  `bench/labels.csv`.
- **Benchmark briefs 06–15**: ten more parts (cylinder, holes, chamfer, shells, bolt flange,
  hemispherical pocket, counterbores, heat sink), ideas from SolidCraft's analytic reference
  cases, written here with their volumes recomputed and checked against reference meshes.
- **Free BIM benchmark track**: briefs `bim-01…04` and tool `ifcopenshell` in
  `bench/run.sh` (`bench/run.sh 'bim-*' ifcopenshell 3`); `bench/ifc_to_stl.py` tessellates
  the agent's IFC into an STL in millimetres for `caxgauge check`.
- **Fly.io benchmark sandbox (`bench/fly/`)**: model-written scripts run on a throwaway
  Machine (`bench/fly/launch.sh`), scored preflight-only there and re-scored with the render
  locally (`bench/rescore.sh`). Adds the `solidcraft` tool to `bench/run.sh` and the
  `BENCH_TMP` / `BENCH_NO_RENDER` env vars; runs now keep `part.stl`.
- **`caxgauge check --source FILE`**: the report shows the part's design script (escaped,
  inert) beside the renders, so the reviewer compares intent with result. Informational —
  never a check, never changes the verdict. `make site` and the benchmark scripts pass it.
  Prompted by the so101 pipette mount: green checks and a plausible render, but reading its
  script next to the views showed four design defects.

### Changed

- **New verdict `preflight-only` (exit 3) for a run without a render.** `--no-render`, or
  no polyfetch, used to give `review` with exit 0, though there was no render for a human
  to review. `fail` still wins over it. Scripts that treated exit 0 from a `--no-render`
  run as success need to accept 3; `bench/run.sh` logs it as `preflight-only`.

### Documentation

- **Research record (`docs/reference/`)**: `vendor-ai.md` (what CAD incumbents shipped in AI
  and what checks it); `landscape.md` updates on free BIM tools, LEAP71/PicoGK, Rhino, Blender,
  PCB (KiCad vs Fusion), Molitor's posts and whitepaper, OpenAI's hardware-engineering
  post, and PhysicsX's Ai.rplane demo; new `engineering-ai-map.md` listing the out-of-scope companies on Molitor's
  partnership map, with reasons and homepages.

### Fixed

- **`report.html` was unreadable on a phone**: no viewport meta tag, so mobile browsers laid
  it out at desktop width and shrank it. Added the tag; the checks table scrolls sideways
  instead of overflowing. A long file-name heading now wraps instead of running off the
  screen.
- **`bench/run.sh` logged every non-zero exit as `fail`**: a crash, a usage error or a broken
  `uv` showed up in `runs.tsv` as a gauge verdict. Now only exit 1 is `fail`; any other
  non-zero is logged as `error-exit-<code>`.
- **`bench/rescore.sh` left the ledger stale**: it re-scored Fly runs with the render but never
  touched `runs.tsv`, so those rows kept their preflight-only verdict. It now writes the new
  verdict into the run's last ledger row.

## [0.2.1] - 2026-10-19

### Fixed

- **Render with a relative `--out` failed every view.** polyfetch runs with its own checkout
  as the working directory, so a relative PNG path (including the default `reports/<stem>`)
  resolved inside that checkout. `render.py` now passes an absolute path; a unit test pins it.

## [0.2.0] - 2026-10-19

### Added

- **M2 wave 0 (#16)**: `caxgauge.verify.types` — the result contract preflight, browser
  check, report and CLI share. `SKIP` never counts toward green; an empty result is not
  green; a browser load with captured errors cannot be a pass; the *necessary, not
  sufficient* label is a constant on the contract.
- **M2 wave 1 (#16)**: `caxgauge.verify.preflight` — file integrity (binary STL structure),
  watertight + winding, bbox within `envelope`, volume within a two-sided `volume_band`. An
  absent bound is `SKIP`; an unparseable file is `FAIL` on every check, never an exception;
  the mesh is never repaired. Headline fixture: a build123d boss sunk 3 mm into its plate
  stays watertight but fails a ±1 % volume band (−2.73 %).
- **M2 wave 1 (#16)**: `viewer/index.html` — static three.js page (vendored three@0.186.1)
  rendering `?mesh=` at named presets `front|iso|top|right`, framed from the mesh bbox. Signals
  `body[data-state]` `rendered`/`error`; contract in `viewer/README.md`.
- **M2 wave 2 prep (#16)**: `caxgauge.verify.substrate` — `serve_viewer(mesh)` serves the
  viewer and mesh from one local origin; env var `CAXGAUGE_POLYFETCH_DIR` names the
  env-borrowed polyfetch checkout (unset: browser legs `SKIP`).
- **M2 wave 2 (#16)**: `caxgauge.verify.render.render_views` — one PNG per camera preset via
  polyfetch's CLI, waiting for `body[data-state="rendered"]`, so an error page times out
  rather than yielding a screenshot. `PASS` only when every requested view produced a real
  PNG ("exit 0 but no output" is a fail); `SKIP` without polyfetch. New `RenderResult` type.
- **M2 wave 2 (#16)**: `caxgauge.verify.browser.browser_load_check` — an in-clone probe
  (polyfetch's own interpreter, `render_session`) waits for `body[data-state]` and reads it
  structurally. `PASS` only on `rendered` with nothing captured; `error`, no verdict, any
  captured error, a probe crash or a timeout is `FAIL`; `SKIP` without polyfetch.
- **M2 wave 3 (#16)**: `caxgauge.report` — `build_report` + `write_report` produce
  `report.json` and `report.html` (render views beside every check). The verdict is only
  `fail` or `review` — never a pass; the necessary-not-sufficient label, the unsupplied
  bounds, and a loud "No render" notice when the render was skipped are always shown.
- **M2 wave 4 (#16)**: `caxgauge check MESH [--envelope X,Y,Z] [--volume-band MIN,MAX]
  [--out DIR] [--no-render]` replaces the stub. Exit `0` = `review`, `1` = `fail`, `2` =
  usage error; prints the verdict, the necessary-not-sufficient label, every skipped check
  and the report path. The headline silent-fusion fixture fails through the CLI.
- `make test_browser`: runs the browser-marked tests against real Chromium when
  `CAXGAUGE_POLYFETCH_DIR` is set; prints `SKIP` otherwise (not part of CI).
- `make audit`: `pip-audit` over the resolved dependencies (local, needs network).

### Fixed

- **Viewer orientation**: camera presets now follow the CAD Z-up convention. They used
  three.js's Y-up, so for a Z-up export `top` showed a side face and `front` showed the top.
  A real-render test pins each view's aspect ratio.
- **Viewer feature edges (M2.1)**: features whose faces share a normal with their
  surroundings (a boss on a plate, seen from `top`) were invisible under flat shading. Edges
  are now drawn (30° threshold); a real-render test checks the boss outline appears.
- **Viewer shipped in the package**: moved from repo-root `viewer/` to
  `src/caxgauge/viewer/`. It used to be found relative to the source checkout, so a consumer
  installing caxgauge got no viewer and rendering would have failed.

## [0.1.0] - 2026-10-09

### Added

- **M1 scaffold (#15)**: `caxgauge` package (Python 3.12, uv), `trimesh` as a core
  dependency, `build123d` behind an optional `cad` extra. `make validate` runs ruff (format,
  lint incl. security), pyright strict, pytest and complexipy — the exact gate CI runs
  (`validate.yaml`). Markdown and link checks run the same `make` targets in CI with pinned, checksum-verified tools (the estate reusable workflow is blocked by this repo's Actions policy);
  `make check_docs` / `make check_links` print `SKIP`, never pass, when their tool is absent.
- `caxgauge` CLI entry point as an honest stub: exits 2 and states that nothing was checked
  until M2 ships.
- Governance: `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `AGENT_LEARNINGS.md`,
  `AGENT_REQUESTS.md`, `.gitmessage`, and `.claude/rules/` (estate rules plus the new
  `verification-honesty.md`).

### Fixed

- One markdown defect in the plan found by the new lint (an unlabelled code block without
  blank lines).

## Docs arc (pre-0.1.0, PRs #1-#28)

Planning and research only, no code. Kept here so the history isn't lost:

- **Design and setup** (#1-#6, #10): README + licence, v0 scoping, the red-team that killed the "authoritative spec
  oracle" design and adopted render-first; a single plan of record with the handoff merged
  in, and an M2 parallel-worktree execution model.
- **Research** (#9, #13, #14, #19, #24, #28): CAx/BIM landscape — world models, specialized
  and fine-tuned LLMs, autoregressive generation, VLMs, the Fusion/Revit MCP ecosystem,
  LEAP71/PicoGK, IFC toolchain and standards (empirically verified), code-compliance
  ingestion, and a first-hand agentic-CAD case study. Citations checked against primary
  sources; anything that couldn't be is labelled unverified in place.
- **Plan corrections** (#21, #23, #26, #27): the reused `struct` check is file-integrity
  only, so trimesh is the real manifold check; CAx scope with the gate/inform inclusion test
  and a data-gated BIM milestone; merge mechanics and polyfetch notes brought up to date.
- **CI** (#11, #12, #20, #22): Dependabot with security grouping, CodeQL — guarded so it
  skips visibly, rather than failing, until Python files exist.
- **Tracking** (#18): milestone issues #15-#17, later #25 (BIM).
