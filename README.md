# ccnl-engine

Italian payroll from versioned CCNL and tax rules: gross, net and employer
cost, each amount traced to the clause or law it comes from.

> **Alpha.** The API may change between minor versions. Check amounts
> against official sources or a payroll professional.

```bash
pip install ccnl-engine
```

Python 3.12 or later.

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

CI runs this example against the built wheel. A year is not payable until
the facts it lists in `blockers` are stated:
[reading a result](https://lucas-puerari.github.io/ccnl-engine/docs/trust/reading-a-result/).

Contributions: [quality and review](https://lucas-puerari.github.io/ccnl-engine/docs/contributing/quality-and-review/). Version history and breaking changes: [GitHub releases](https://github.com/lucas-puerari/ccnl-engine/releases).

## Limits

- Not legal or tax advice, a payroll provider or a filing service.
- Few totals are compared with an independent payroll yet: see
  [what is verified](https://lucas-puerari.github.io/ccnl-engine/docs/trust/what-is-verified/)
  and the [validation matrix](https://lucas-puerari.github.io/ccnl-engine/docs/trust/validation-matrix/).

[Documentation](https://lucas-puerari.github.io/ccnl-engine/docs/) · [Demo](https://lucas-puerari.github.io/ccnl-engine/demo/) · [Contracts](https://lucas-puerari.github.io/ccnl-engine/docs/contracts/) · [MIT license](LICENSE)
