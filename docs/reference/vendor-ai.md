---
title: Incumbent CAD vendors' AI features — what shipped, how it is used, what it checks
purpose: Reference for the vendor AI tools named in the 2026-10-23 "vendor war" timeline; not needed to build
created: 2026-10-23
updated: 2026-12-27
validated_links: 2026-12-26
status: reference
---

# Incumbent CAD vendors' AI features

The starting point is Dirk Molitor's timeline of vendor AI launches (`landscape.md` §3.2,
2026-10-23). This file collects what Dassault, Siemens, Autodesk, Ansys/Synopsys and PTC
actually shipped, how people use it, and what — if anything — checks the output.

**How it was researched.** Read-only research agents (2026-10-23) fetched vendor pages,
press releases and forums; bot-blocked pages went through polyfetch's browser tier, headed
under `xvfb-run` where needed. Claims marked **✓** were re-fetched and quoted by the lead
before writing; the rest are the agents' first-party reads with URL and date, not re-checked.
Second-party sources (trade press, resellers, forums) are labelled. Vendor figures (speed-ups,
"30 %") are marketing claims with no published method. Dates in the timeline video were
approximate; corrected dates below come from first-party sources.

**Added 2026-12-26:** the BIM vendors the timeline left out (Bentley, the Nemetschek brands,
Trimble). Their sections rest on vendor pages read that day, not on the timeline, and carry no
✓ marks. All claims in them are the vendors' own; nothing was installed or run.

**Vendor MCP servers as agent integrations** (Bentley, Archicad, Allplan, Vectorworks and
others) are tabled in the ai-agents-research knowledge base, in the "Manufacturing and
industrial" section of its [business API integrations doc][aar-biz]. That table covers how an
agent connects; this file keeps what each vendor shipped and what checks the output.

## The pattern across all five vendors

1. **Almost everything is an assistant, not a generator.** Most launches are chat or
   command assistants grounded in the vendor's own documentation (NX Design Copilot, Onshape
   AI Advisor, Creo AI Advise, Ansys Engineering Copilot). They answer questions; they don't
   touch geometry.
2. **Geometry generation is mostly announced, not shipped.** Autodesk Neural CAD
   (announced Sept 2025) is still "evolving" a year later; AutoAssemble and agentic PLM carry
   "forward-looking" disclaimers; Onshape AI Agents are "expected soon" (PTC NEXT on 2026-12-01 "introduces" them with no
   availability date, see PTC below); Ansys GeomAI shipped
   but with no stated maturity label.
3. **The real shipped route for agents is MCP and API scripting.** Fusion MCP (desktop),
   Fusion Data MCP, Fusion Compute MCP (cloud, public beta), Autodesk Assistant's script
   execution, Onshape's FeatureScript MCP Server. These let an agent drive the CAD tool.
4. **No vendor offers an independent check of what the AI made.** The checks on offer are
   human ones: approve the plan before it runs (Autodesk Assistant), confirm the change
   (Siemens AI BOM agent), "engineer review" (Dassault). Ansys GeomAI leaves physics checks
   to an optional step the user adds. Nothing resembled a deterministic check of the result on
   2026-10-23. **Narrowed 2026-12-18:** Siemens' Designcenter 2612 has an agent that runs its
   rule checks (see Siemens below). The gap that remains is a check that is independent of the
   vendor's own tool, works on an exported file and needs no licence.
5. **Second-party evidence is thin.** Most trade coverage rewrites press releases. The
   useful exceptions are user forum threads, quoted below.

## Dassault Systèmes

- **AI companions AURA, LEO, MARIE** ✓ — on 3DEXPERIENCE CATIA R2026x FD03 (blog, 2026-07-28):
  "Virtual Companions – AURA, LEO, and MARIE – are now globally available on the
  3DEXPERIENCE platform SaaS". LEO "interfaces directly with CATIA and SIMULIA tools to build
  models and process data". In SOLIDWORKS (blog, 2026-04-13) ✓, LEO covers "generating
  assemblies to converting images to meshes, running simulation studies, or troubleshooting
  design errors". SaaS only; not in CATIA V5 (GoEngineer, reseller, 2026-10-01). Dassault's
  own LEO "is a separate product from Leo AI" (the startup, `landscape.md` §3.2).
- **3DEXPERIENCE over MCP** — the [platform page][d-3dx] (read 2026-12-18) says customers can
  connect their own AI agents through MCP services, and that critical changes and large data
  updates need human review before they run. No tool list or availability is stated.
- **CATIA Command Intelligence** — suggests inputs and next commands inside Part Design and
  Generative Shape Design (3DSwym community post, 2025-11-20). The "30 % design-speed-up"
  figure is attributed to CATIA's CEO by DEVELOP3D (2025-12-16), with no method. Assists only.
- **DELMIA AI NC programming** — feature recognition and generative toolpaths (blog,
  2026-04-22): "Generic geometries (holes, basic pockets) work perfectly"; "Complex user
  features may require multiple know‑how cells"; "The programmer remains the
  decision‑maker". Output is toolpaths, not solids; the Virtual Twin collision simulation is
  the nearest check.
- **Usage pattern (second-party):** GoEngineer — "it is important to be diligent in
  checking what these tools are producing". No independent user reports found.

## Siemens

- **NX Design Copilot** — "AI-based natural language interface" for answers and
  documentation (press release, 2025-07-01). Assists only. Leo AI, a competitor, notes it is
  grounded in Siemens documentation, "not your part file" (second-party, motivated).
- **Nine industrial copilots** ✓ — CES 2026 release (2026-01-14): "Siemens will deploy nine
  new AI-powered copilots… this will include Teamcenter, Polarion, and Opcenter". **The
  other six are not named** in any source found.
- **Teamcenter AI BOM agent** ✓ — Teamcenter blog (2026-06-23, Teamcenter 2606; the video
  said Aug 2026): "a BOM-aware agentic experience that is embedded in PLM. It can understand
  bill of materials (BOM) structures, analyze impact, and execute changes within governed
  workflows", with human confirmation for BOM updates. PLM data, not geometry.
- **Added 2026-12-26: Teamcenter Product Cost Management MCP server** — described in the
  [release 2612 blog][s-tcpcm] (2026-11-23, read 2026-12-26). Model-agnostic; an agent can
  search parts and build bills of materials and process, under role-based permissions.
  Costing data, not geometry.

- **Designcenter 2612: MCP server and Validation Agent** — Siemens' [release blog][s-2612]
  (2026-12-03, read 2026-12-18; vendor claims):
  - The MCP server connects language models to Designcenter to create and query designs, and
    turns reference images into parametric models. No AI client is named. Availability, tool
    list, permissions and undo aren't stated.
  - The Validation Agent takes a plain-language request and runs the matching **Check-Mate**
    checks on parts, assemblies and drawings. The post doesn't explain Check-Mate; we read it
    as Siemens' fixed rule checker. DFM Advisor checks milling, drilling and injection
    molding.
  - **Relevance:** fixed rules decide, as in this gauge. But a model picks which rules run,
    while here the bounds are declared up front, so a wrong pick there could leave a fault
    unchecked. The post doesn't say the checks run on what the MCP server generates, and doesn't say
    how a check that could not run is reported.

## Autodesk

- **Fusion Compute MCP — public beta** ✓ (blog, 2026-09-15): a cloud-hosted MCP server;
  "More than 7,000 endpoints behind a single execute tool"; "export STL or STEP with a
  browser-viewable link"; works "without requiring a local Fusion installation". Limits:
  "Two concurrent sessions per user", one-hour sessions, 15-minute idle stop; needs a Fusion
  licence and a Fusion Team hub. **Relevance:** the first route for an agent to drive Fusion
  from a Linux host (Fusion itself still has no confirmed Linux build) and hand the STL to
  `caxgauge check` — a candidate Fusion track for the benchmark.
- **Fusion MCP (desktop)** — local server for a running Fusion (blog, 2026-05-07); the
  general form of the Claude connector (`landscape.md` §3.5). **Fusion Data MCP Server** —
  cloud, data/PDM only, no geometry (blog, 2026-07-02).
- **Autodesk Assistant script execution** ✓ (blog, 2026-04-29): it can "now write and execute
  scripts against the Fusion API"; "Coverage is tied to the API"; scripts are ephemeral
  unless kept. DEVELOP3D calls this "prompt-to-API" — not an Autodesk product name. A user
  forum (cadforum.cz, second-party) warns generated scripts can call API methods that don't
  exist. Assistant went GA on 2026-09-15; its documented loop is ask → confirm → execute — a
  human approves the *plan*, nobody checks the *result*.
- **Added 2026-12-26: Inventor MCP Server** — a local server for a running, signed-in
  Inventor, documented for [Inventor 2027.2][a-inv] and later (read 2026-12-26). It reads and edits parts and assemblies, and its
  [tool reference][a-invt] lists `execute_python_script` and `execute_ilogic_code`. Autodesk
  says these run with the user's Windows permissions and that the Python screening "is not a
  sandbox". **Relevance:** drives a desktop, Windows, licensed tool; approval depends on the
  AI client, and nothing described checks the resulting model.
- **Neural CAD** — announced 2025-09-16 as "upcoming commercial availability"; the Fusion
  roadmap (2026-02-12) says "working toward"; Autodesk Research (2026-06-16) "still evolving".
  The AU 2026 roundup drops the name. DEVELOP3D: "cannot yet guarantee perfect precision".
  No hands-on user report found.
- **AutoAssemble, AutoTimeline, agentic PLM** — announced at AU 2026 with Autodesk's
  disclaimer that they are "forward-looking and currently in development". Not shipped.

## Ansys / Synopsys

- **Ansys GeomAI** (blog, 2026-03-11, 2026 R1) — "learns from reference geometries and
  produces new concepts", sampled from a learned "latent space". Performance checks via
  SimAI or solvers are an optional step the user adds. Ansys itself says "CAD parameters
  remain essential for detailed design" (2026-07-16). No maturity label, export path or
  independent user report found.
- **Engineering Copilot** (2025-07-29) — a documentation/support assistant (AnsysGPT);
  needs an AnsysGPT AI+ licence. **AgentEngineer** — chip and PCB design agents (EDA), GA
  planned end of 2026; not mechanical CAD.

## PTC

- **Onshape AI Advisor** (2025-04-15) and its in-model version (2025-10-14) — a documentation
  chat assistant that "does not have access to your data". A forum user (billy2, Oct 2025)
  compared it with Gemini and found Gemini better on one question — the only hands-on
  comparison found in this survey.
- **Onshape FeatureScript MCP Server** — shipped 2026-08-13 (`landscape.md` §3.2). **Onshape
  AI Agents** — announced 2026-07-14 under Onshape Labs as "expected soon".
- **Added 2026-12-26: Onshape Agents and more MCP servers** — PTC NEXT [release][p-next]
  (2026-12-01, read 2026-12-26; vendor claims). Onshape "introduces" agents that build and
  test custom features and automate import and export, with permission controls and audit
  trails, plus MCP servers for metadata, import/export, drawings and rendering. No
  availability date is stated. **Relevance:** more routes to drive Onshape; any test runs
  inside PTC's own tool.
- **Added 2026-12-26: Codebeamer and Arena over MCP** ([release][p-next2], 2026-12-01). The release calls
  Codebeamer's access read-only and gives Arena "MCP connectivity to popular AI tools" with
  Arena Intelligence. The Codebeamer AI MCP Server is a preview there, and the PTC session
  below says it works under existing user permissions; a PTC [session][p-cb] puts its first
  version in Codebeamer AI 1.3, December 2026. Requirements and PLM data, not geometry.
- **Onshape's own "5 Ways Teams Can Leverage the Onshape FeatureScript MCP Server"**
  (2026-09-30, read directly — corrects an earlier search-synthesis date of 2026-08-20).
  Five use cases for the same MCP server above (text → FeatureScript): standards-encoded
  parametric custom features, reusable function libraries, specialised-workflow features,
  consolidating many features into one parametric feature ("consolidate those 60 features
  into a single parametric feature"), and integrated analysis. Names the LLMs it works with
  as "Claude, Microsoft Copilot, Gemini, and Perplexity." **No robot-assembly use case** —
  generation-side, same as the MCP server itself, no new verification capability.
- **Onshape × NVIDIA Isaac Sim, multi-agent CAD-to-robotics prep** (2026-06-01, read
  directly). A pipeline that uses "the Onshape MCP (Model Context Protocol) server" and
  multiple specialised agents for "verifying geometry, inferring mates, correcting issues,
  and delivering a simulation-ready asset" — in the post's own words — "without manual
  intervention." **Not independent verification of the resulting model** — it prepares a
  simulation input, the same shape as the SimReady Central pipeline (`landscape.md` §3.2),
  not a check of whether the CAD design itself is correct. Also not a robot-assembly use
  case specifically, despite the name — it's geometry-to-simulation prep.
- **Creo AI Assistant** (Creo 13, 2026-06-10) — *Advise* (free, documentation answers, "does
  not analyze model context") and *Assist* (beta, Advanced AI licence, model-aware). PTC
  Community, 2026-06-15 ✓ (second-party): "Only Creo AI Advise is going to work. The Creo AI
  Assist is not ready yet and still not accessible".

## Bentley

**Added 2026-12-26.**

- **MCP servers across the engineering products** — the [MCP servers page][b-mcp] (read
  2026-12-26) says they let any MCP client, such as Claude or GitHub Copilot, drive Bentley
  applications through their Python or command APIs. It lists STAAD.Pro, STAAD Foundation
  Advanced, MicroStation, SACS (tech preview), iTwin IoT, AssetWise ALIM, ProjectWise,
  PLS-CADD, TOWER and PLS-POLE. PLS-CADD's is read-only. Several are on request.
- **MicroStation MCP** — opened to all MicroStation 2026.2 users as a preview; the [blog][b-ms]
  (2026-11-18) says Bentley had planned the commercial release for MicroStation 2027. The
  [MCP servers page][b-mcp] says it reads, creates and changes DGN elements through the Python
  API, and carries the preview label and a caveat: scripts can't reach files or the internet, but
  MicroStation key-ins run over MCP may write files.
- **Relevance:** an agent can write infrastructure models here, inside a licensed application.
  The blog says the AI helps users check its own work and the engineer still checks every
  result: a self-check, not an independent one. Neither page read mentions IFC.

## Nemetschek: Graphisoft, Allplan, Vectorworks, Solibri

**Added 2026-12-26.**

- **Archicad 30 MCP (beta)** — no release date is given on the Graphisoft pages read. The
  built-in AI Assistant and a [public MCP server][g-pub] for
  desktop AI clients, on the Collaborate and Max plans ([AI solutions page][g-ai], read
  2026-12-26). The [tool groups][g-tools] cover querying, data extraction, inspection, batch
  property edits with preview and confirm, model health checks and running menu commands. No
  group for creating walls, slabs or other elements is listed. The server can only do what the
  [Archicad API exposes][g-lim], and a modal dialog blocks it until a person clicks.
- **Allplan 2027 and Allplan Max** ([press release][al-pr], 2026-10-28) — the [AI Center
  help][al-help] (read 2026-12-27) lists one item under its MCP Servers heading: Workflow
  Builder, which gives outside AI agents controlled access to Allplan tools and projects.
  Feature Builder, under its own heading, builds custom PythonParts from an AI IDE. The same
  page lists AI BIM Modeler (native BIM elements from images or PDFs) and AI BIM
  Analyst (data completeness, element validation, quantities). It gives no tool list for
  Workflow Builder.
- **Vectorworks MCP server** — a public beta for subscription customers, on request
  ([2027 Update 2][vw-u2], 2026-11-24). It runs locally and lets an AI application read the
  open file, create and edit objects and run commands.
- **Solibri AI assistant** — introduced as a beta in Solibri 26.6.0 for Premium customers
  ([release notes][so-rel], 2026-06-30). It helps set up rules, run checks, query components
  and work with issues. In 26.12.0 ([release notes][so-rel2], 2026-12-16) it can draft a
  scriptable Python checking rule, and it comes to the IDS Editor as a beta. The notes describe a
  built-in assistant; neither names an MCP server or agent API.
- **Relevance:** Archicad and Vectorworks (both in beta) and Allplan now give outside agents
  a route into their tools; Allplan's page says only "access to Allplan tools and
  projects". The pages read don't show an independent check of what the agent wrote, or
  MCP tools for IFC. In Solibri, rules check the model, but a model helps choose and set them
  up, the same caveat as Siemens above.

## Trimble: SketchUp and Tekla

**Added 2026-12-26.**

- **SketchUp Connector for Claude** — an MCP connector that builds `.skp` models from text,
  sketches or floor plans in a cloud SketchUp session ([SketchUp blog][t-su], 2026-05-08; read
  2026-12-26). It is for SketchUp subscribers and needs a Claude account and a Trimble ID. Trimble says Claude verifies the
  geometry step by step, which is the generator checking itself. The post doesn't mention IFC.
- **Tekla Structures** — at Trimble Dimensions ([press release][t-dim], 2025-11-10) the User
  Assistant, Developer Assistant and AI Cloud Fabrication Drawings were announced as
  available, and the Tekla Model Assistant as due in Trimble Labs in Q4 2025. The release
  names no MCP server for Tekla. Its current state was not read at source.

## What this means for this project

- **Nothing here replaces an independent check** of generated geometry. Most vendors put a human
  in the loop and stop there. Siemens (2026-12) comes closest, with an agent that runs rule
  checks inside its own licensed tool.
- **Fusion Compute MCP is actionable:** it could add a Fusion track to the benchmark, run
  from a Linux host or a Fly.io machine, scored by `caxgauge check` like the build123d and
  OpenSCAD tracks. Needs a Fusion licence; the beta caps concurrency. Not started — see plan
  §5 BENCH.
- **Everything else is information, not a dependency.**
- **Added 2026-12-26:** the BIM vendors ship agent routes into native models (DGN,
  Archicad, Allplan, Vectorworks, SketchUp). The pages read show no check that is independent
  of the vendor's own tool, works on an exported file and needs no licence.

## Sources

First-party (vendor): Dassault — [CATIA R2026x FD03][d-catia] ✓, [SOLIDWORKS AI
companions][d-sw] ✓, [DELMIA AI-assisted programming][d-delmia], [Command Intelligence
community post][d-ci]. Siemens — [NX Summer 2025][s-nx], [CES 2026 copilots][s-ces] ✓,
[AI BOM agent][s-bom] ✓, [Designcenter 2612][s-2612]. Autodesk —
[Fusion Compute MCP][a-compute] ✓, [Fusion MCP][a-mcp],
[Fusion Data MCP][a-data], [Assistant script execute][a-script] ✓, [neural CAD
announcement][a-neural], [AU 2026 workflows][a-au26]. Ansys — [GeomAI][an-geomai],
[latent space blog][an-latent], [2025 R2 release][an-r2]. PTC — [Onshape AI Advisor][p-adv],
[in-model Advisor][p-adv2], [Onshape Labs][p-labs], [Creo 13][p-creo], [FeatureScript MCP
Server 5 use cases][p-mcp5] ✓, [Onshape × Isaac Sim multi-agent orchestration][p-isaac] ✓.

Second-party: [DEVELOP3D on CATIA R2026x][2-d3d], [GoEngineer on AI in CATIA][2-goeng],
[Onshape forum, in-model Advisor][2-onforum], [PTC Community, Creo AI beta][2-creo] ✓.

**Added 2026-12-26**, first-party: Bentley — [MCP servers][b-mcp], [MicroStation MCP][b-ms].
Graphisoft — [AI solutions][g-ai], [public MCP connection][g-pub], [MCP tools][g-tools],
[limitations][g-lim]. Allplan — [Max 2027 release][al-pr], [AI Center
help][al-help]. Vectorworks — [2027 Update 2][vw-u2]. Solibri — [June 2026 release
notes][so-rel], [26.12.0 notes][so-rel2]. Trimble — [SketchUp Connector][t-su], [Dimensions 2025][t-dim].
Autodesk — [Inventor MCP Server][a-inv], [its tools][a-invt].
Siemens — [Product Cost Management 2612][s-tcpcm]. PTC — [PTC NEXT, Onshape][p-next],
[PTC NEXT, portfolio][p-next2], [Codebeamer AI session][p-cb].

[a-inv]: https://help.autodesk.com/cloudhelp/ENU/ADSKMCP-InventorMcp/files/ADSKMCP_InventorMcp_autodesk_inventor_mcp_html.html
[a-invt]: https://help.autodesk.com/cloudhelp/ENU/ADSKMCP-InventorMcp/files/inventormcp_tools.html
[s-tcpcm]: https://blogs.sw.siemens.com/teamcenter/whats-new-teamcenter-product-cost-management-2612/
[p-next]: https://www.ptc.com/en/news/2026/ptc-advances-the-future-of-ai-driven-product-design-at-ptc-next
[p-next2]: https://www.ptc.com/en/news/2026/ptc-next-delivers-new-wave-of-products-and-ai-capabilities
[p-cb]: https://www.ptc.com/en/resources/ptc-next-on-demand/codebeamer-2027-in-focus-codebeamer-ai

[b-mcp]: https://www.bentley.com/en/infrastructure-ai/mcp-servers/
[b-ms]: https://www.bentley.com/en/blog/microstation-mcp-ai/
[g-ai]: https://www.graphisoft.com/en-us/plans-and-products/ai-solutions/
[g-pub]: https://help.graphisoft.com/AC/30/INT/Topics/001_GettingHelp/AI_Assistant/public_mcp_connection.html
[g-tools]: https://help.graphisoft.com/AC/30/INT/Topics/001_GettingHelp/AI_Assistant/SupportedMCPTools.html
[g-lim]: https://help.graphisoft.com/AC/30/INT/Topics/001_GettingHelp/AI_Assistant/LimitationsMCP.html
[al-pr]: https://www.mynewsdesk.com/de/allplan/pressreleases/nemetschek-group-unveils-allplan-max-2027-a-new-standard-for-ai-driven-engineering-3474668
[al-help]: https://help.allplan.com/Allplan/2027-0/1033/AICenter/500.htm
[aar-biz]: https://github.com/qte77/ai-agents-research/blob/main/docs/cc-native/plugins-ecosystem/CC-business-api-integrations.md
[vw-u2]: https://www.vectorworks.net/en-US/newsroom/2027-update-2
[so-rel]: https://www.solibri.com/articles/solibri-release-notes-june-2026
[t-su]: https://sketchup.trimble.com/en/blog/article/sketchup-claude-connector
[so-rel2]: https://www.solibri.com/articles/solibri-release-notes-december-2026
[t-dim]: https://www.prnewswire.com/news-releases/trimble-highlights-ai-strategy-and-innovation-at-dimensions-user-conference-302609896.html

[d-catia]: https://www.3ds.com/products/catia/blog/industrial-ai-arrives-catia-virtual-companions-and-generative-experiences-r2026x-fd03/
[d-sw]: https://blogs.solidworks.com/products/solidworks/meet-the-solidworks-ai-design-companions/
[d-delmia]: https://www.3ds.com/products/delmia/blog/how-reduce-cnc-programming-time-ai-assisted-cam-software/
[d-ci]: https://3dswym.3dexperience.3ds.com/post/catia-user-community/command-intelligence-r2026x_vI6xhOylQFywZV_sjCaq3Q
[d-3dx]: https://www.3ds.com/products/3dexperience
[s-nx]: https://news.siemens.com/fr-ca/siemens-designcenter-nx-summer-2025/
[s-ces]: https://news.siemens.com/en-us/siemens-unveils-technologies-to-accelerate-the-industrial-ai-revolution-at-ces-2026/
[s-bom]: https://blogs.sw.siemens.com/teamcenter/ai-bom-agent-plm-engineering-change/
[s-2612]: https://blogs.sw.siemens.com/designcenter/designcenter-2612-release-design-without-limits/
[a-compute]: https://www.autodesk.com/products/fusion-360/blog/fusion-compute-mcp/
[a-mcp]: https://www.autodesk.com/products/fusion-360/blog/introducing-the-fusion-mcp-opening-fusion-to-ai-powered-workflows/
[a-data]: https://www.autodesk.com/products/fusion-360/blog/introducing-the-autodesk-fusion-data-mcp-server/
[a-script]: https://www.autodesk.com/products/fusion-360/blog/autodesk-assistant-script-execute-update/
[a-neural]: https://adsknews.autodesk.com/en/news/upcoming-3d-generative-ai-foundation-models/
[a-au26]: https://www.autodesk.com/products/fusion-360/blog/ai-powered-workflows-coming-to-autodesk-fusion/
[an-geomai]: https://ansys.synopsys.com/blog/introducing-ansys-geomai-software
[an-latent]: https://ansys.synopsys.com/blog/latent-space-engineering-design
[an-r2]: https://ansys.synopsys.com/news-center/press-releases/7-29-25-r2-accelerates-innovation-with-ai
[p-adv]: https://www.ptc.com/en/news/2025/ptc-announces-onshape-ai-advisor-and-onshape-government
[p-adv2]: https://www.ptc.com/en/news/2025/ptc-announces-latest-Onshape-AI-advisor-release
[p-labs]: https://www.ptc.com/en/news/2026/onshapelabs
[p-creo]: https://www.ptc.com/en/news/2026/ptc-brings-ai-powered-guidance-to-the-design-environment-with-creo-13
[p-mcp5]: https://www.onshape.com/en/blog/featurescript-mcp-server-use-cases-text-code-cad
[p-isaac]: https://www.onshape.com/en/blog/multi-agent-orchestration-cad-robotics-ptc-onshape-nvidia
[2-d3d]: https://develop3d.com/cad/catia-r2026x-adds-aura-ai-and-browser-version/
[2-goeng]: https://www.goengineer.com/blog/ai-in-catia
[2-onforum]: https://forum.onshape.com/discussion/28972
[2-creo]: https://community.ptc.com/system-administration-175/creo-ai-beta-174453

## Not verified

- The six unnamed Siemens copilots; Linux support for every product above; STL/STEP export
  for Neural CAD and GeomAI output; the detail of Onshape Agents' permission model; a "Creo AI
  Automate" tier (secondhand only); any dated, hands-on user report for Neural CAD, GeomAI,
  Fusion Compute MCP or Fusion Data MCP (none found).
- **Added 2026-12-26:** Tekla's AI features after the 2025-11-10 announcement; whether any of
  the BIM vendors' MCP servers writes or exports IFC; Archicad element creation over MCP;
  Allplan Workflow Builder's tool list. No BIM vendor server was installed or run.
- The timeline dates not re-checked per vendor (see `landscape.md` §3.2).
