# Get started

## Install

Python 3.12 or later:

```bash
pip install ccnl-engine
```

Pin the version for reproducible results: a ruleset update changes amounts.

## Calculate one month

```python
from datetime import date
from ccnl_engine import EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput
from ccnl_engine.inputs import Permanent

result = PayrollEngine.bundled().calculate_period(PeriodInput(
    run=PayrollRun.regular(year=2026, month=6),
    payment_date=date(2026, 6, 28),
    employment=Employment(ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent()),
    employer=EmployerProfile(headcount=Headcount(50)),
))
print(result.period_gross, result.period_net, result.is_payable, result.blockers)
```

This first result is not payable. The blockers identify facts you must supply. See [Reading a result](../trust/reading-a-result.md) for the difference between a calculated amount and a payable one.

[Reading a result](../trust/reading-a-result.md) explains why an unstated
fact may block payment; [what is verified](../trust/what-is-verified.md)
explains the evidence behind the rules.

## Next steps

- [Find a CCNL and its levels](../examples.md#find-a-ccnl-and-its-levels).
- [Compare a case](../examples.md#compare-an-example-payslip).
- [Compute a full year](../engine/index.md#full-year-calculate_competence_year).
- [Import opening state](../engine/opening-state.md) or
  [integrate the engine](../engine/integration.md).
- [Check contract coverage](../contracts/index.md) and the
  [capability matrix](../contracts/capability-matrix.md).
