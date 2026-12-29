# Requires GNU Make >= 3.82 for .ONESHELL
# macOS ships 3.81: brew install make, then use gmake
ifeq ($(filter oneshell,$(.FEATURES)),)
$(error GNU Make >= 3.82 required. macOS: brew install make, then use gmake)
endif

.SILENT:
.ONESHELL:
.PHONY: \
	setup_uv setup setup_cad \
	autofix lint type test test_cov test_browser test_ifc check_complexity validate audit check_docs check_links \
	site graph landscape release_smoke \
	help
.DEFAULT_GOAL := help


# -- config --
VERBOSE ?= 0
ifeq ($(VERBOSE),0)
RUFF_QUIET := --quiet
PYTEST_QUIET := -q --tb=short --no-header
PYRIGHT_QUIET := > /dev/null
else
RUFF_QUIET :=
PYTEST_QUIET :=
PYRIGHT_QUIET :=
endif


# MARK: SETUP


setup_uv: ## Install uv package manager (if missing)
	if command -v uv > /dev/null 2>&1; then
		echo "uv already installed: $$(uv --version)"
	else
		echo "Installing uv ..."
		curl --proto '=https' --tlsv1.2 -LsSf https://astral.sh/uv/install.sh | sh
		echo "NOTE: restart your shell or run 'source $$HOME/.local/bin/env' to add uv to PATH"
	fi

setup: setup_uv ## Install runtime + dev + test dependencies
	uv sync

setup_cad: setup_uv ## Install build123d (optional cad extra)
	uv sync --extra cad


# MARK: QUALITY


autofix: ## Auto-format and fix lint issues (use before committing)
	uv run ruff format . $(RUFF_QUIET) && uv run ruff check . --fix $(RUFF_QUIET)

lint: ## Check formatting + lint (fails on issues, does not fix)
	uv run ruff format --check . $(RUFF_QUIET) && uv run ruff check . $(RUFF_QUIET)

type: ## Run pyright (strict) type checking
	uv run pyright src scripts $(PYRIGHT_QUIET)

test: ## Run tests (cad/browser/ifc-marked tests excluded by default)
	uv run pytest $(PYTEST_QUIET)

test_cov: ## Run tests with coverage report
	uv run pytest --cov=caxgauge --cov-report=term-missing $(PYTEST_QUIET)

# Real Chromium via the env-borrowed polyfetch checkout; SKIP, never PASS, when it is not set.
test_browser: ## Run browser-marked tests (real render); needs CAXGAUGE_POLYFETCH_DIR, else SKIP
	if [ -n "$$CAXGAUGE_POLYFETCH_DIR" ] && [ -d "$$CAXGAUGE_POLYFETCH_DIR" ]; then
		uv run pytest -m browser $(PYTEST_QUIET)
	else
		echo "test_browser: SKIP — set CAXGAUGE_POLYFETCH_DIR to a polyfetch-scrape checkout (Chromium: make -C <it> doctor)"
	fi

# IfcOpenShell is bench tooling, not a package dependency: borrowed at this pinned version. The
# import check first, so a missing library fails here instead of skipping every test quietly.
IFC_WITH := --with ifcopenshell==0.9.0.post1
test_ifc: ## Run ifc-marked tests (bench/ifc_facts.py on IfcOpenShell-built models)
	uv run $(IFC_WITH) python -c "import ifcopenshell" && \
		uv run $(IFC_WITH) pytest -m ifc $(PYTEST_QUIET)

check_complexity: ## Check cognitive complexity (max 15/function)
	uv run complexipy src/caxgauge/ --max-complexity-allowed 15

validate: lint type test check_complexity ## Full Python gate — the exact CI gate (validate.yaml)
	echo "validate: PASS (lint + type + test + complexity)"

# Network-bound, so not part of validate; Dependabot security updates cover CI.
audit: ## Scan resolved dependencies for known vulnerabilities (pip-audit, needs network)
	reqs="$$(mktemp)"
	trap 'rm -f "$$reqs"' EXIT
	uv export --no-hashes --no-emit-project --quiet -o "$$reqs"
	uvx pip-audit -r "$$reqs"

# Docs/link checks report SKIP, never PASS, when their tool is absent (verification-honesty).
check_docs: ## Lint markdown (globs: .markdownlint-cli2.jsonc, rules: .markdownlint.json); SKIP if absent
	if command -v markdownlint-cli2 > /dev/null 2>&1; then
		markdownlint-cli2
	else
		echo "check_docs: SKIP — markdownlint-cli2 not installed (npm install -g markdownlint-cli2)"
	fi

check_links: ## Check links in Markdown and site HTML (reads lychee.toml, needs network); SKIP if lychee is absent
	if command -v lychee > /dev/null 2>&1; then
		lychee --no-progress '**/*.md' 'site/**/*.html'
	else
		echo "check_links: SKIP — lychee not installed (https://github.com/lycheeverse/lychee/releases)"
	fi


# MARK: SITE


SO101 ?= ../so101-biolab-automation

# Sample reports for GitHub Pages (pages.yml deploys site/). Needs real renders, so it refuses
# to run without polyfetch + Chromium, and each part must get its expected verdict (exit 0 =
# review, 1 = fail; 3 = preflight-only, no render, is never expected) — a broken environment
# would otherwise publish all-`fail` or render-less pages.
site: ## Regenerate site/ sample reports (needs CAXGAUGE_POLYFETCH_DIR + the so101 checkout)
	set -e
	if [ -z "$$CAXGAUGE_POLYFETCH_DIR" ] || [ ! -d "$$CAXGAUGE_POLYFETCH_DIR" ]; then
		echo "site: needs CAXGAUGE_POLYFETCH_DIR (a polyfetch-scrape checkout)"; exit 2
	fi
	uv run --directory "$$CAXGAUGE_POLYFETCH_DIR" polyfetch doctor
	expect() {
		want="$$1"; shift
		rc=0; uv run caxgauge check "$$@" || rc=$$?
		if [ "$$rc" -ne "$$want" ]; then echo "site: expected exit $$want, got $$rc: $$*"; exit 1; fi
	}
	fixtures=tests/fixtures/make_fixtures.py
	expect 0 tests/fixtures/good.stl --envelope 21,16,11 --volume-band 2990,3010 --source $$fixtures --orbit --out site/good-box
	expect 0 tests/fixtures/feature_absorbed_intended.stl --envelope 41,41,14 --volume-band 8540,8720 --source $$fixtures --orbit --out site/boss-intended
	expect 1 tests/fixtures/feature_absorbed_buggy.stl --envelope 41,41,14 --volume-band 8540,8720 --source $$fixtures --orbit --out site/boss-buggy
	expect 0 $(SO101)/hardware/stl/so101/pipette_mount_so101.stl --source $(SO101)/src/hardware/cad/so101/pipette_mount.py --intent tests/fixtures/pipette_mount.intent.json --section z@38.5 --orbit --out site/so101-pipette-mount
	echo "site: regenerated site/ (index.html is hand-written; commit both)"

# Rerun after editing docs/landscape-decisions.md or docs/reference/landscape-videos.md:
# tests/test_doc_graph.py fails when the committed JSON differs from a fresh build.
graph: ## Rebuild site/graph/doc-graph.json from the landscape decision file (stdlib only)
	uv run python scripts/build_doc_graph.py

# Rerun after editing docs/landscape-decisions.md: tests/test_landscape_page.py fails when the
# committed page differs from a fresh build.
landscape: ## Rebuild site/landscape/index.html from the landscape decision file (stdlib only)
	uv run python scripts/build_landscape_page.py


# MARK: RELEASE


# Before a minor or major tag: site/ on 7 device presets (scripts/release_smoke.py). Exits 2
# when polyfetch is absent — an unrun release check must not read as green.
release_smoke: ## Load site/ pages on a phone/tablet/desktop matrix in Chromium; needs CAXGAUGE_POLYFETCH_DIR
	uv run python scripts/release_smoke.py


# MARK: HELP


help: ## Show available recipes grouped by section
	echo "Usage: make [recipe]"
	echo ""
	awk '/^# MARK:/ { \
		section = substr($$0, index($$0, ":")+2); \
		printf "\n\033[1m%s\033[0m\n", section \
	} \
	/^[a-zA-Z0-9_-]+:.*?##/ { \
		helpMessage = match($$0, /## (.*)/); \
		if (helpMessage) { \
			recipe = $$1; \
			sub(/:/, "", recipe); \
			printf "  \033[36m%-18s\033[0m %s\n", recipe, substr($$0, RSTART + 3, RLENGTH) \
		} \
	}' $(MAKEFILE_LIST)
