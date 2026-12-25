# Rules

The rules layer is the versioned knowledge base that the engine reads at
runtime. It contains no computation logic — only structured data loaded by
the loaders and validated against Pydantic schemas.

Three kinds of rules exist:

| Kind | What it holds | Format |
|---|---|---|
| **CCNL** | Salary tables, seniority amounts, apprenticeship tracks, work-rule parameters | JSON per contract |
| **Tax** | IRPEF brackets, deductions, contribution ceilings — by year | JSON per year |
| **Surtax** | Regional and municipal addizionale brackets — by year | JSON per year |

## How the knowledge base is structured

```
src/ccnl_engine/knowledge/
├── ccnl/
│   └── data/           ← one JSON file per contract (e.g. metalmeccanico-federmeccanica.json)
├── tax/
│   └── data/           ← one JSON file per year (e.g. 2026-industria.json)
├── surtax/
│   └── data/
│       ├── regionale-2026.json    ← regional brackets, all regions
│       └── comunale-2026.json     ← municipal brackets, ~7 000 comuni
└── __version__         ← dataset version string (e.g. "2026.2")
```

All files are bundled inside the Python package and read via
`importlib.resources` — no filesystem paths, no network access.

## Versioning

The entire knowledge base carries a single dataset version (`__version__`,
e.g. `"2026.2"`). It is bumped whenever any data file changes.

Every CCNL JSON additionally carries a per-contract `ruleset.version` and a
`ruleset.source_hash` (SHA-256 of the file content). The loaders verify the
hash at load time and raise `DataIntegrityError` on mismatch: tampered or
accidentally edited files are caught before any computation. The identity
of each ruleset is public through the engine:

```python
from ccnl_engine import PayrollEngine

ruleset = PayrollEngine.bundled().inspect_ruleset("metalmeccanico-federmeccanica")
print(ruleset.id, ruleset.version, ruleset.readiness)
```

The ruleset identity is propagated into every `Calculation` so a payroll
figure can be reproduced exactly from any historical snapshot. See
[Trust: Versioning](../trust/decisions.md#versioning).

## CCNL JSON schema

Each CCNL file follows schema version `0.6`. The top-level keys:

| Key | Type | Description |
|---|---|---|
| `schema_version` | string | Schema revision (e.g. `"0.6"`) |
| `meta` | object | Identity: CNEL code, name, sector, signatories, sources, extraction metadata |
| `coverage` | object | Implementation status: `gross`, `net`, `work_rules`, plus `notes` |
| `parameters` | object | Contract-wide parameters: hourly divisor, additional months, seniority |
| `levels` | array | One object per classification level: code, base salary time-series, allowances |
| `apprenticeship` | array | Apprenticeship tracks (under-classification or percentage) |
| `ruleset` | object | Identity for integrity verification: `id`, `version`, `source_hash`, `verification_status` |
| `work_rules` | object | Time supplements, absence, leave, and sickness rules |

### `meta.family`

The contract family of the CCNL, an id of the central catalog
`knowledge/agreement/family/catalog.json`, with the reason of the
assignment and, for a multi-sector text, the related families:

```json
{
  "id": "metalmeccanica",
  "reason": "Metalworking and installation crafts: same production, craft employers.",
  "related": []
}
```

A family groups the CCNLs of one productive sector across employer size,
legal form and signatories; the catalog states for each family its
assignment criteria. The family is descriptive: no rule, rate or contribution regime is
inherited from it, and it is independent of `tax_sector` and of the CNEL
code. An id the catalog does not hold is rejected when the file loads, in
the bundle and in a custom repository alike. Schema `0.6` made the field
required; a file of an earlier schema is rejected and needs `meta.family`
and `"schema_version": "0.6"`.

### `meta.sources`

Every fact in a CCNL file must trace back to a primary source. The `sources`
array on `meta` lists all documents used during extraction:

```json
{
  "document_id": "tabelle-retributive-commercio-2024",
  "title": "Tabelle retributive CCNL Terziario...",
  "kind": "tabella_retributiva",
  "url": "https://...",
  "published_on": "2024-03-28"
}
```

Individual payable rules (levels, salary periods, allowances, seniority,
additional months) also carry a `provenance` record with a `status`
(`verified`, `derived`, `assumed` or `missing`) that pins the exact
`source_document`, `section`, and extraction metadata for that specific
fact. See [Trust: Provenance](../trust/what-is-verified.md).

### `coverage.notes`

Coverage notes explain what is modelled, what is simplified, and what is
absent. Four `kind` values:

| Kind | Meaning |
|---|---|
| `source` | Records which source document was used and why |
| `info` | Documents a modelling decision or derivation (e.g. hourly divisor formula) |
| `simplification` | Marks a deliberate approximation — something real that the model gets slightly wrong |
| `missing` | Data the engine supports but the file lacks; names the `capability` it leaves partial |

`simplification` notes are the most important for callers: they are the
known errors. Each one states its `monetary_impact` on what the engine
computes from the bundle (`yes`, `no`, `unknown`). One that can move an
amount (`yes` or `unknown`) names its `capability` and declares the
`limitation` the engine records on the runs it concerns; a file that leaves
one unmapped does not load:

```json
{
  "kind": "simplification",
  "text": "Overtime bands over 48 weekly hours are not modelled.",
  "capability": "overtime",
  "monetary_impact": "yes",
  "limitation": {
    "variant": "higher_overtime_bands",
    "applies_when": {"levels": ["C1"], "effective_from": "2026-01-01"},
    "remediation": "Model the bands over 48 weekly hours."
  }
}
```

`applies_when` narrows the runs: `trigger` (`run`, or `outside_input` when
the fact has no request field), `contract_types`, `levels`,
`worker_categories`, `run_kinds`, `seniority_months_from`, `headcount_from`,
`subsectors`, `hired_by` (an element kept by who was in service on a past day),
`effective_from`, `effective_until`. The limitation id is `<ccnl id>/<variant>`; see
[Model limitations](../trust/reading-a-result.md#model-limitations). Every
simplification appears on the contract's documentation page, under "Known
simplifications".

## Tax rules

Tax rules are loaded by year and employer size. The loader selects the
appropriate INPS rate tier (based on `num_employees`) and applies the
correct IRPEF bracket schedule:

```python
from ccnl_engine.inputs import TaxSector
from ccnl_engine.repository import BundledKnowledgeRepository

rules = BundledKnowledgeRepository().load_year_rules(2026, TaxSector.INDUSTRIA, 50)
```

The sector must match the CCNL's `meta.tax_sector`. Valid values:
`terziario`, `industria`, `edilizia`, `credito`, `artigianato`,
`pubblica-amministrazione`, `lavoro-domestico`, `agricoltura`.

## Surtax rules

Regional and municipal surtax tables are loaded by the engine for the tax
year. The caller selects them with `regione` and `comune_belfiore` on the
`PeriodFacts` of the run; a component whose code is `None` is
skipped. See [Fiscal computation](../engine/surtax.md#surtax-decisions).

```python
from ccnl_engine.catalog import municipalities, regions

print(len(regions(2026)), len(municipalities(2026)))
```

The `SurtaxRules` object covers all Italian regions and ~7 000 comuni
(identified by their codice catastale).
