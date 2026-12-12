# Get started

## Install

Install `main` for these examples (Python 3.12+); pin a commit for reproducible results:

```bash
pip install "ccnl-engine @ git+https://github.com/lucas-puerari/ccnl-engine@main"
```

PyPI 0.5.1 has a different API; use its [quickstart](https://pypi.org/project/ccnl-engine/0.5.1/).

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
