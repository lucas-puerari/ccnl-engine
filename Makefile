.DEFAULT_GOAL := help
.PHONY: help setup format check lint typecheck complexity architecture test \
	mutation generate rehash docs demo

CODE := src tests scripts
PYTHON := uv run python
# A few workers, not one per core: each test worker loads the whole bundle.
PYTEST_WORKERS ?= 2
MUTATION_WORKERS ?= 2

help:  ## List the commands
	@grep -hE '^[a-z]+:.*## ' $(MAKEFILE_LIST) | sed -E 's/:.*## /|/' | column -t -s '|'

setup:  ## Install the dependencies and the git hooks
	uv sync --locked --group dev
	uv pip install -e .
	git config core.hooksPath .githooks

# Quality gates

check: lint typecheck complexity architecture test  ## Run every quality gate

format:  ## Format the code and fix what lint can fix
	uv run ruff format $(CODE)
	uv run ruff check --fix $(CODE)

lint:  ## Check style and format
	uv run ruff check $(CODE)
	uv run ruff format --check $(CODE)

typecheck:  ## Check the types
	uv run mypy src tests
	uv run mypy scripts --explicit-package-bases

complexity:  ## Check the cognitive complexity
	uv run complexipy $(CODE)

architecture:  ## Check the dependency tiers and the test tree
	$(PYTHON) scripts/architecture/check.py
	$(PYTHON) scripts/quality/test_tree/check.py
	$(PYTHON) scripts/quality/test_tree/duplicate/check.py

test:  ## Run the tests (PYTEST_WORKERS=2)
	COVERAGE_CORE=sysmon uv run pytest -n $(PYTEST_WORKERS) --dist worksteal

# mutmut changes [tool.mutmut] source_paths and runs the tests against them, in the
# background and at the lowest priority.  MODULE narrows the run to a glob of
# mutant names (MODULE='italian_payroll_engine.fund.health.rules.*'): only those modules
# are scored, and scripts/quality/mutation/record.json is left alone.
LOW_PRIORITY := $(if $(shell command -v taskpolicy),taskpolicy -b) nice -n 19

mutation:  ## Run the mutation tests (MODULE='glob' for a few modules)
	$(LOW_PRIORITY) $(PYTHON) scripts/quality/mutation/run.py run \
		--max-children $(MUTATION_WORKERS) $(if $(MODULE),'$(MODULE)')
	$(PYTHON) scripts/quality/mutation/check.py --min-score 93.0 \
		$(if $(MODULE),--modules '$(MODULE)')

# Generated files

generate:  ## Rebuild the manifest and the generated pages
	$(PYTHON) scripts/knowledge/manifest/build.py
	for page in contract_page contract_example trust_count coverage_matrix \
		capability_matrix review_plan validation_matrix; do \
		$(PYTHON) scripts/documentation/$$page/generate.py || exit 1; \
	done
	$(PYTHON) scripts/census/generate.py
	$(PYTHON) scripts/completeness/report.py

rehash:  ## Recompute the hashes of the edited agreements
	$(PYTHON) scripts/knowledge/update.py

# Local servers

docs: generate  ## Serve the documentation
	uv run zensical serve

DEMO := demo/release

demo:  ## Build, try and serve the demo on port 8080
	rm -rf $(DEMO)/site $(DEMO)/packages
	uv build --wheel --out-dir $(DEMO)/packages --quiet
	npm install --no-save --prefix $(DEMO) pyodide@0.27.0 \
		pdfjs-dist@4.10.38 daisyui@5.7.50 \
		@fontsource-variable/ibm-plex-sans@6.0.1 @fontsource/ibm-plex-mono@6.0.1
	cp demo/smoke.mjs $(DEMO)/smoke.mjs
	node $(DEMO)/smoke.mjs $(DEMO)/packages/*.whl demo/app.py demo/payslip.py \
		demo/payslip.js tests/integration/demo/payslip/fixtures/zucchetti_commercio.txt
	$(PYTHON) -m scripts.distribution.site.build --wheels $(DEMO)/packages \
		--modules $(DEMO)/node_modules --build local --out $(DEMO)/site
	python3 -m http.server 8080 --directory $(DEMO)/site --bind 127.0.0.1

# Targets of this machine alone, when there are any: not in the repository.
-include .claude/local.mk
