# Test suite

The layout below follows the
[Architecture contract](../docs/engine/architecture-contract.md#test-tree):
three categories, directories that mirror the code, test files named after the
role of the module they test, or kept in the directory of that module.

## Categories

```text
tests/
├── conftest.py  README.md
├── knowledge/
│   └── italian_payroll_engine/   legal scenarios, normative oracles, reference and observed payslips
├── unit/
│   └── italian_payroll_engine/   one module, never a whole payslip
└── integration/
    ├── italian_payroll_engine/   public API, loaders, repositories, pipeline, state
    ├── demo/
    └── scripts/       tooling and the static rules of the repository
```

Where a test goes depends on what it does, never on why it was written:

1. It calculates no payslip: `unit/`. It checks one module, with values built by
   hand or with the data of a contract.
2. It calculates a payslip and compares it with a cited text or an official
   example: `knowledge/`.
3. It calculates a payslip to see the modules work together, or checks the public
   API or a script: `integration/`.

`tests/unit/conftest.py` makes a payroll run fail in `unit/`, so a test in the
wrong folder does not pass.

The unit tests cover every line and every branch of the package alone; CI fails
below 100%. The other two folders do not count towards it.

Mutation testing is a measure, not a folder: a campaign changes the code on
purpose and counts the changes that no unit test notices. Every module must reach
the minimum score with its unit tests alone: a payslip would say that something
broke, not where.

A behaviour of a module is asserted once:
`scripts/quality/test_tree/duplicate/check.py` fails on two tests that are copies.
Extend the file that is there before adding one. Invalid inputs of one module are
one parametrised table: the input, the field and the message of the error.

A mutant meets first the tests in the folder that mirrors its module, and the
others only when they all pass (`scripts/quality/mutation/run.py`): a test next
to the module it checks makes the campaign faster.
`make mutation MODULE='italian_payroll_engine.fund.health.rules.*'` runs mutmut on one
module at low priority with `MUTATION_WORKERS` (2) children, then checks the
scores of the modules the glob matches, without touching
`scripts/quality/mutation/record.json`; without `MODULE` it runs every module
and rewrites that record. The record is the last whole campaign: a pull request
that adds a module does not repeat it, because its required check scores every
module added or changed, and a release runs the whole campaign on its commit.

Under each category the path mirrors the code: a directory of
`tests/<category>/italian_payroll_engine/` is a directory of `src/italian_payroll_engine/`, or
the directory of one module (`period/services/` holds the tests of
`period/services.py`); of
`integration/scripts/` one of `scripts/`, of `integration/demo/` one of
`demo/`. A dataset directory of JSON may sit right below one
(`period/reference_case/`, `catalog/synthetic_contract/`). The few knowledge
directories that group tests by theme are listed, with their reason, in
`scripts/quality/test_tree/check.py`, which `make architecture` and CI run.

A unit test, and an integration test below a mirror root directory, is
named after the module it tests: `src/italian_payroll_engine/x/y/z.py` is tested by
`tests/<category>/italian_payroll_engine/x/y/test_z.py` or `test_z_<behaviour>.py`.
Knowledge tests, the public API tests at the root of
`integration/italian_payroll_engine/` and the repository-rule tests of
`integration/scripts/` keep descriptive names
(`test_pension_fund_prevedi.py`, `test_public_exports.py`).

A knowledge test, and a public API test, imports `italian_payroll_engine` only through
the public API: the root and `italian_payroll_engine.inputs`, `.events`, `.results`
and `.catalog`.

Besides tests, a directory holds only `conftest.py`, `builders[_x].py`
(request and state builders), `oracles[_x].py` (normative oracles) and
`support[_x].py` (helpers of a test family). A builder or oracle lives with
the category of its main consumer; another category may import it. Tests
never import each other. At most five directories under `tests/` before a
file.

## Ownership

Each behaviour has one owning category; another may touch it, but only for
what it alone can show.

| Category | Owns |
|---|---|
| unit | formula, value object, local boundary |
| integration, below a mirror root directory | wiring, loaders, pipeline, state transitions |
| integration, root of `italian_payroll_engine/` | contract and shape visible to the consumer |
| integration, `scripts/` | tooling and the static rules of the repository |
| knowledge | correctness against an independent source |

A public API or knowledge test checks a few public outcomes, the assurance
and the lineage; it does not repeat every assertion of the unit test. Share
input builders; do not share helpers that hide assertions, since they make
an oracle opaque.

A regression test goes into the file of the behaviour it protects, named
after that behaviour, not into a file collecting past bugs. Strict xfails
document a known wrong result: keep their reason and the error they raise.

## Knowledge data

| Path under `knowledge/italian_payroll_engine/` | Holds |
|---|---|
| `period/reference_case/` | reference cases: one regular period pinned to a signed salary table, checked by `scripts/provenance/check.py` |
| `<concept>/oracles.py` | hand-written calculators of the rules (IRPEF, family deductions, surtaxes, contributions, withholding), written from the sources without importing the engine |
| `period/oracles.py` | full-payslip oracles built on the rule oracles |
| `period/observed_payslip/` | anonymous transcriptions of real and teaching payslips (one JSON per payslip, amounts as printed): evidence of how payrolls apply the rules, never a signed source. Part of them is converted from the gold annotations of the BurocrazIA dataset (albertobarnabo/burocrazia on Hugging Face, Apache-2.0) |

`integration/italian_payroll_engine/catalog/synthetic_contract/` holds the
expected CCNL values the bundled-contract loader tests compare against.
Name a dataset after its role, never `data`, `expected` or `samples`.
