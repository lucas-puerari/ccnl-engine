# Contributing

Thank you for helping. You do not need to write code: a well described error is already a contribution.

## Never post personal data

Issues and pull requests are public. Do not post a payslip, a name, a tax code, an employer's name or any other personal data, even with parts blacked out. The contract, the level, the period and the two amounts are enough.

## Report an error

Open an [issue](https://github.com/lucas-puerari/italian-payroll-engine/issues/new/choose) and pick a form:

- **Wrong amount**: the engine and your payslip or pay table disagree.
- **Data error**: a value or a rule does not match the text of the contract. Give the page and the exact words.
- **Bug**: the library fails or does something you do not expect.

## Set up the project

You need Python 3.12 or later, [uv](https://docs.astral.sh/uv/) and `make`.

[Fork the repository](https://github.com/lucas-puerari/italian-payroll-engine/fork), then clone your fork:

```bash
git clone https://github.com/YOUR-USERNAME/italian-payroll-engine.git
cd italian-payroll-engine
git remote add upstream https://github.com/lucas-puerari/italian-payroll-engine.git
make setup
make help
```

## Change a contract

Amounts and rules live in `src/italian_payroll_engine/knowledge/`, not in the code.

1. Start from the signed text or an official table. A summary on a website is not a source.
2. Record the document, its hash, the page and the exact words next to the value.
3. If the text is silent or can be read in two ways, say so in the rule. Do not present a reading as if it were printed.
4. Add a test in `tests/knowledge/` whose expected amount comes from the text or from a calculation by hand, never copied from the engine.
5. Run `make rehash` and `make generate`.
6. Do not raise a contract to `ai_verified` or `human_verified` without the evidence listed in [quality and review](docs/contributing/quality-and-review.md) (in Italian). A review entry lists only what was really read.

## Change the code

- Keep it small: one problem for each pull request. For a new feature, open an issue first.
- A missing fact must never become a silent zero: the engine reports what it does not know.
- Every change needs tests. A test goes in `tests/unit`, `tests/integration` or `tests/knowledge`, by what it does: see [tests/README.md](tests/README.md). New code is covered on every branch and typed.
- Do not lower a threshold or widen a baseline to make a check pass.

### Adding an input
Declare and validate it in `PeriodInput` or its owning group (`Employment` or `PeriodFacts`).
Declare it in `PeriodCalculationRequest`, forward it in `PeriodInput.calculation_request`, and classify its default in `default/`.

### Adding a running total
Declare the cash account field and wire the run's delta into the closing state.
Declare and map its `OpeningBalances` field, then classify the default in `default/fact/policies.py`.
Bump `PeriodState.SCHEMA_VERSION`, add a migration and freeze a state for the new version.
Run `uv run pytest -q -n 0 -p no:cacheprovider --no-cov --tb=line tests/integration/italian_payroll_engine/default/test_declarations.py`.

## Open a pull request

Work happens on your fork; only the maintainer writes to this repository.

1. Create a branch on your fork from the latest `main` of this repository: `git fetch upstream && git switch -c fix/short-name upstream/main`. The name starts with `feature/`, `fix/`, `docs/`, `test/`, `refactor/` or another commit type.
2. Run `make check`.
3. Write commits and the title as `<type>(<scope>): <description>`, for example `fix(textile): start date of the care insurance`.
4. Push the branch to your fork and open a pull request to `main` here.
5. Fill in the template: what, why, how. Leave "Allow edits by maintainers" on, so that the branch can be kept up to date.

Every check must be green before the merge, and pull requests are squashed into one commit. The maintainer reviews and merges.

## Use of AI

You may use AI tools. You answer for what you submit: read it, check every quote and page number against the document, and say in the pull request which values only an AI has read.

## Language

Code, data, commits and pull requests are in English. The documentation and the demo are in Italian. Issues can be in either.

## License

By contributing you agree that your work is released under the [MIT license](LICENSE).
