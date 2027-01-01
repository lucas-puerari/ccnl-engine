# italian-payroll-engine

Italian payroll from versioned rules: gross, net and employer cost, each amount
traced to the clause or law it comes from. The rules are tax law and the CCNL,
the national collective labour agreement of each trade.

> **Alpha.** The API may change between minor versions. Check amounts
> against official sources or a payroll professional.

There are two ways to use it, in the [demo](https://lucas-puerari.github.io/italian-payroll-engine/demo/), which is in Italian, and in Python:

- **[Check a payslip](#check-a-payslip):** compare the totals printed on a
  payslip with those the engine calculates for the same month.
- **[Simulate a year of pay](#simulate-a-year-of-pay):** from a CCNL and a level
  to every payslip of the year, with gross, net and employer cost.

```bash
pip install italian-payroll-engine
```

Python 3.12 or later.

## Check a payslip

State the month, the CCNL, the level and the totals of the payslip.
[Try it in the demo](https://lucas-puerari.github.io/italian-payroll-engine/demo/payslip.html), which reads them from the PDF.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import Permanent
from italian_payroll_engine.results import compare_totals

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=1),
        payment_date=date(2026, 1, 27),
        employment=Employment(
            ccnl_id="commercio-confcommercio", level_code="4", contract_type=Permanent()
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
    )
)
payslip = {"gross": Decimal("1781.68"), "net": Decimal("1500.00")}
comparison = compare_totals(result, payslip)
for line in comparison.differences:
    print(line.total, line.expected, line.engine, line.difference)
print(comparison.matches)  # False: the net of the payslip is lower
```

A difference is not yet an error of the payslip: `result.blockers` lists the
facts the engine does not know, such as the municipality and the months before.

If the amount of a contract looks wrong,
[report it](https://github.com/lucas-puerari/italian-payroll-engine/issues/new?template=wrong-amount.yml):
a few short fields, no payslip and no personal data.

## Simulate a year of pay

State the CCNL, the level and the type of contract.
[Try it in the demo](https://lucas-puerari.github.io/italian-payroll-engine/demo/simulator.html).

```python
from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
)
from italian_payroll_engine.catalog import search_ccnls
from italian_payroll_engine.inputs import Permanent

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

A year is not payable until the facts it lists in `blockers` are stated:
[reading a result](https://lucas-puerari.github.io/italian-payroll-engine/docs/trust/reading-a-result/).

CI runs both examples against the built wheel.

Contributions: [how to contribute](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/CONTRIBUTING.md) and [quality and review](https://lucas-puerari.github.io/italian-payroll-engine/docs/contributing/quality-and-review/) (in Italian). Version history and breaking changes: [GitHub releases](https://github.com/lucas-puerari/italian-payroll-engine/releases).

## Limits

- Not legal or tax advice, a payroll provider or a filing service.
- Saved states remain readable from the first release (`v0.1.0`, schema 30)
  onward. For earlier schemas, recalculate the payroll or import opening balances.
- Few totals are compared with an independent payroll yet: see
  [what is verified](https://lucas-puerari.github.io/italian-payroll-engine/docs/trust/what-is-verified/)
  and the [validation matrix](https://lucas-puerari.github.io/italian-payroll-engine/docs/trust/validation-matrix/).

[Documentation](https://lucas-puerari.github.io/italian-payroll-engine/docs/) · [Demo](https://lucas-puerari.github.io/italian-payroll-engine/demo/) · [Contracts](https://lucas-puerari.github.io/italian-payroll-engine/docs/contracts/) · [MIT license](LICENSE)
