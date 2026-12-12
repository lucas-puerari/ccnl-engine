# ccnl-engine

[![PyPI version](https://img.shields.io/pypi/v/ccnl-engine?logo=pypi&logoColor=white)](https://pypi.org/project/ccnl-engine/)
[![Python](https://img.shields.io/pypi/pyversions/ccnl-engine?logo=python&logoColor=white)](https://pypi.org/project/ccnl-engine/)
[![CI](https://github.com/lucas-puerari/ccnl-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/lucas-puerari/ccnl-engine/actions/workflows/ci.yml)
[![Coverage](https://lucas-puerari.github.io/ccnl-engine/coverage-badge.svg)](https://github.com/lucas-puerari/ccnl-engine/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/lucas-puerari/ccnl-engine/blob/main/LICENSE)

The open, auditable second opinion for Italian payroll. A Python engine
that computes gross, net and employer cost according to the CCNL from
versioned rules with cited sources, for payroll and HR teams that want to
verify and explain a payslip. Every result reports `is_payable`: whether
the checks of the engine's mode found anything that blocks its amounts
([what it means](#what-is_payable-means)).

> **Alpha.** The API can change between minor versions: pin a version and
> read the [release notes](https://github.com/lucas-puerari/ccnl-engine/releases). No support, service level or warranty
> ([policy](https://lucas-puerari.github.io/ccnl-engine/docs/trust/data-operations/#versioning-and-support)).
> Most bundled CCNLs are extracted and not yet reviewed, and only the totals
> listed under [Independent comparisons](#independent-comparisons) have been
> matched against a payroll provider or an official example:
> `is_payable` is the outcome of the engine's own checks, not a validation
> of the amounts.

## Installation

The latest release on PyPI is 0.5.1:

```bash
pip install "ccnl-engine==0.5.1"
```

0.5.1 predates the API on this page (`PayrollEngine`, `is_payable`,
`blockers`, the modes): its own quickstart is on
[PyPI](https://pypi.org/project/ccnl-engine/0.5.1/). This README, the
[documentation](https://lucas-puerari.github.io/ccnl-engine/docs/) and the
[demo](https://lucas-puerari.github.io/ccnl-engine/demo/) follow `main`,
which is not released yet. To run the example below, install `main` from
source, pinned to a commit for anything you keep:

```bash
pip install "ccnl-engine @ git+https://github.com/lucas-puerari/ccnl-engine@main"
```

Python 3.12 or later. No other service is needed: the CCNL data ship with the
package.

## Example

```python
from ccnl_engine import CompetenceYearPlan, EmployerProfile, Employment, Headcount, PayrollEngine
from ccnl_engine.catalog import search_ccnls
from ccnl_engine.inputs import Permanent

engine = PayrollEngine.bundled()  # mode="simulation", the default

# Find the CCNL and its levels: no file name to know in advance.
(contract,) = search_ccnls("terziario, distribuzione")
print(contract.ccnl_id, [level.code for level in engine.list_levels(contract.ccnl_id)])

year = engine.calculate_competence_year(
    CompetenceYearPlan(
        year=2026,
        employment=Employment(
            ccnl_id=contract.ccnl_id, level_code="4", contract_type=Permanent()
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
    )
)
print(year.annual_gross, year.annual_net, year.annual_employer_cost)
print(year.is_payable)  # False: the facts left unstated are in year.blockers
for blocker in year.blockers[:3]:
    print(blocker.code.value, blocker.feature, blocker.detail)
```

Every pull request and every release run this example against the wheel
they build, checking the contract, the totals, `is_payable` and the
blockers. More in
[Getting started](https://lucas-puerari.github.io/ccnl-engine/docs/getting-started/)
and the [examples](https://lucas-puerari.github.io/ccnl-engine/docs/examples/).

## What `is_payable` means

`is_payable` is `True` when the checks of the engine's mode find no
blocker; `blockers` lists every reason they found, and
`is_net_pay_payable` and `is_employer_cost_complete` narrow the answer to
one total. It says what the engine checked, not that a payroll provider
agrees with the amounts.

- **`simulation`, the default** of `PayrollEngine.bundled()`: the readiness
  of the CCNL ruleset is reported in `result.rulesets`, not enforced. A run
  on an `exploratory` CCNL with every fact stated can return
  `is_payable=True`.
- **`operational`**, `PayrollEngine.bundled(mode="operational")`: the same
  amounts, plus a `ruleset_not_production` blocker unless the CCNL ruleset
  is `production` with `verified` confidence and its next review date
  (`review_due`) is not before the payment date of the run. Only the CCNL
  ruleset carries a readiness tier today: tax, INPS and surtax rulesets
  never raise this blocker. See
  [Readiness](https://lucas-puerari.github.io/ccnl-engine/docs/trust/reading-a-result/#simulation-and-operational-modes).
- **Two defaults still choose the calculation branch without a blocker**:
  `Employment.employment_period` (a full month and full ratei, even for a
  hire or a termination within the month) and `Employment.weekly_hours`
  (full time). State both.
- **External validation is partial.** A total is matched against an
  independent output (a payroll provider, a real payslip or an official
  worked example) only in the scenarios listed under
  [Independent comparisons](#independent-comparisons), which the
  [validation matrix](https://lucas-puerari.github.io/ccnl-engine/docs/trust/validation-matrix/)
  shows as `provider output`. Elsewhere gross, contributions, tax, net, TFR
  and employer cost are checked against hand recomputations from the same
  sources only where the matrix shows `hand oracle`; most bundled CCNLs
  have no check of these totals. Of the input packets of the `production`
  CCNLs, ready for a payroll provider, only those listed under
  [Independent comparisons](#independent-comparisons) hold a provider
  output; the others are `engine_provisional`: they pin what the engine
  computes today and validate nothing until a provider computes them
  ([pilot packets](https://lucas-puerari.github.io/ccnl-engine/docs/trust/validation-packet/#the-packets-of-the-production-ccnls)).
  The reviews of the bundle are AI reviews.


## Independent comparisons

Each row is one scenario computed by an independent payroll program on the
same synthetic inputs; a total is matched within its tolerance, or its
difference is explained item by item in the packet, or it was not compared.
A match holds for that scenario only.

<!-- validation-summary:start -->

<!-- Generated by scripts/documentation/validation_matrix/generate.py: do not edit. -->

| CCNL | Level | Scenario | Compared with | Totals matched | Difference explained | Not compared |
|---|---|---|---|---|---|---|
| `commercio-confcommercio` | 4 | ordinary month, 2026-03, synthetic inputs | PagheOpen 02.80.34 | gross, tfr | — | base_salary, employee_contributions, employer_contributions, tax, net, employer_cost |
| `metalmeccanico-federmeccanica` | C3 | ordinary month, 2026-03, synthetic inputs | PagheOpen 02.80.34 | base_salary, gross, employee_contributions, tax, net, tfr | — | employer_contributions, employer_cost |
| `metalmeccanico-federmeccanica` | C3 | termination, 2026-04, synthetic inputs | PagheOpen 02.80.34 | base_salary | gross, employee_contributions, tax, net, tfr | employer_contributions, employer_cost |

Totals matched against any independent output (provider packets, real payslips, official worked examples), per CCNL:

- `commercio-confcommercio`: base_salary, gross, tfr
- `edilizia-ance-impiegati`: base_salary
- `funzioni-locali-aran`: base_salary
- `industria-turistica-federturismo`: base_salary
- `metalmeccanico-federmeccanica`: base_salary, gross, employee_contributions, tax, net, tfr
- `pubblici-esercizi-fipe-angem-ristorazione-collettiva`: base_salary
- `pubblici-esercizi-fipe-angem`: base_salary
- `turismo-federalberghi`: base_salary

Employer cost has no independent comparison for `commercio-confcommercio`, `edilizia-ance-impiegati`, `metalmeccanico-federmeccanica`, `pubblici-esercizi-fipe-angem`, `pubblici-esercizi-fipe-angem-ristorazione-collettiva`, `turismo-federalberghi` among the `production` CCNLs.

<!-- validation-summary:end -->

## What it does

- Gross pay from the CCNL tables: base salary, seniority increments,
  allowances, extra monthly payments, part time and apprenticeship.
- Net pay: INPS contributions, IRPEF with deductions and credits, regional and
  municipal surtaxes, TFR.
- Employer cost: employer contributions, contractual funds, TFR.
- Single runs, competence years and tax years, with the state carried between
  them and the conguaglio.
- Work events: overtime, night and holiday work, absences, sickness, bonuses.
- On every result: `is_payable` under the chosen mode, the `blockers` and
  the decisions taken, each traced to a ruleset version and a source.

## What it does not do

- It is not legal or tax advice, and it does not replace a payroll provider.
- It files nothing: no F24, UniEmens or Certificazione Unica.
- Second-level (company or territorial) agreements are not bundled: their
  monthly elements are a caller input (`SecondLevelElement`), not data.
- The INAIL premium is computed on the rate the employer states
  (`EmployerProfile.inail_rate`); without it the employer cost is
  incomplete and blocked, the net pay is not.
- Computed only when the request states the fact: the modelled
  contribution exemptions, the una tantum a CCNL's data carry, personal
  withholdings, the 730-4 settlement, income from other withholding agents
  and the Art. 15 TUIR medical expenses and letter f) premiums at the
  conguaglio (see [What the engine computes on a stated fact](https://lucas-puerari.github.io/ccnl-engine/docs/trust/what-is-verified/#what-the-engine-computes-on-a-stated-fact)).
- Not computed: other hiring incentives, supplementary health and
  bilateral funds of the CCNLs whose data do not model them, una tantum
  the data do not carry, other Art. 15 charges, and the rounding of the
  net to the euro. The
  [capability matrix](https://lucas-puerari.github.io/ccnl-engine/docs/contracts/capability-matrix/)
  lists every gap.
- It does not guess facts: an unstated fact that changes an amount blocks
  payment instead of taking a default, except the employment dates and the
  weekly hours ([above](#what-is_payable-means)).

## Links

- [Documentation](https://lucas-puerari.github.io/ccnl-engine/docs/)
- [Demo](https://lucas-puerari.github.io/ccnl-engine/demo/), in the browser
- [CCNL catalog](https://lucas-puerari.github.io/ccnl-engine/docs/contracts/)
  and [capability matrix](https://lucas-puerari.github.io/ccnl-engine/docs/contracts/capability-matrix/)
- [How reliable is a result](https://lucas-puerari.github.io/ccnl-engine/docs/trust/reading-a-result/)

## License

[MIT](https://github.com/lucas-puerari/ccnl-engine/blob/main/LICENSE). The
figures come from publicly available CCNL tables and statutory rates as of the
dates in the data files: verify them against official sources or a qualified
payroll professional.
