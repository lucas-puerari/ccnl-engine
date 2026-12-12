.PHONY: setup format check lint typecheck complexity architecture test mutation generate rehash docs demo

SITE := demo/release/site
# Parallel test workers: a few, not one per core (each loads the whole bundle).
PYTEST_WORKERS ?= 2
PACKAGES := demo/release/packages

# Setup

setup:
	uv sync --locked --group dev
	uv pip install -e .
	git config core.hooksPath .githooks

# Quality gates

format:
	uv run ruff format src tests scripts
	uv run ruff check --fix src tests scripts

check: lint typecheck complexity architecture test

lint:
	uv run ruff check src tests scripts
	uv run ruff format --check src tests scripts

typecheck:
	uv run mypy src tests
	uv run mypy scripts --explicit-package-bases

complexity:
	uv run complexipy src tests scripts

architecture:
	uv run python scripts/architecture/check.py
	uv run python scripts/quality/test_tree/check.py

test:
	COVERAGE_CORE=sysmon uv run pytest -n $(PYTEST_WORKERS) --dist worksteal

# Mutation testing: mutmut runs tests/mutation against [tool.mutmut]
# source_paths. MODULE narrows the run to a mutant name glob
# (MODULE='ccnl_engine.fund.health.rules.*'); empty, every module. The run is
# kept off the foreground: background QoS and lowest priority, a few mutmut
# children and one thread per numeric library. With MODULE the check scores
# only the modules the glob matches and leaves
# scripts/quality/mutation/record.json alone: only a full run rewrites it.
MUTATION_WORKERS ?= 2
MODULE ?=
MUTATION_ENV := OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
	VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
LOW_PRIORITY := $(if $(shell command -v taskpolicy),taskpolicy -b) nice -n 19

mutation:
	$(MUTATION_ENV) $(LOW_PRIORITY) uv run mutmut run \
		--max-children $(MUTATION_WORKERS) $(if $(MODULE),'$(MODULE)')
	uv run python scripts/quality/mutation/check.py --min-score 93.0 \
		$(if $(MODULE),--modules '$(MODULE)')

# Generated artefacts: knowledge manifest and documentation pages

generate:
	uv run python scripts/knowledge/manifest/build.py
	uv run python scripts/documentation/contract_page/generate.py
	uv run python scripts/documentation/contract_example/generate.py
	uv run python scripts/documentation/trust_count/generate.py
	uv run python scripts/documentation/coverage_matrix/generate.py
	uv run python scripts/documentation/capability_matrix/generate.py
	uv run python scripts/documentation/review_plan/generate.py
	uv run python scripts/documentation/validation_matrix/generate.py
	uv run python scripts/census/generate.py
	uv run python scripts/completeness/report.py

rehash:
	uv run python scripts/knowledge/update.py

# Local servers

docs: generate
	uv run zensical serve

demo:
	rm -rf $(SITE) $(PACKAGES)
	uv build --wheel --out-dir $(PACKAGES) --quiet
	mkdir -p $(SITE)/wheels/local $(SITE)/i18n
	sed "s/WHEEL_VERSION/$$(uv version --short)/g" demo/index.html > $(SITE)/index.html
	sed -e "s/WHEEL_VERSION/$$(uv version --short)/g" -e "s/WHEEL_BUILD/local/g" demo/ui.js > $(SITE)/ui.js
	cp demo/app.py demo/payslip.py demo/style.css demo/validation.json $(SITE)/
	sed -e "s/WHEEL_BUILD/local/g" demo/payslip.js > $(SITE)/payslip.js
	npm install --no-save --prefix demo/release pdfjs-dist@4.10.38
	mkdir -p $(SITE)/vendor/pdfjs
	cp demo/release/node_modules/pdfjs-dist/build/pdf.min.mjs demo/release/node_modules/pdfjs-dist/build/pdf.worker.min.mjs $(SITE)/vendor/pdfjs/
	cp $(PACKAGES)/*.whl $(SITE)/wheels/local/
	cp demo/localization/*.json $(SITE)/i18n/
	python3 -m http.server 8080 --directory $(SITE) --bind 127.0.0.1
