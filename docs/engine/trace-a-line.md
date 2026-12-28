# Tracing a payslip line

Use this path to find the code behind a payslip amount. For example, start at `run_contributions` for an INPS line.

Where each total of a run is computed, from the facade to the rule, so a
wrong amount on a payslip leads to its code. Every step below is a
function you can set a breakpoint on; the decisions of the result
(`result.decisions`) name the rule and the inputs each one used.

## The common path of every run

1. `api.py`: `PayrollEngine.calculate_period` checks the input and opens
   the decimal context of the call.
2. `period/input/services.py`: `period_request` turns the public
   `PeriodInput` into the internal `PeriodCalculationRequest`.
3. `period/services.py`: `calculate_period` runs the pipeline of the run:
   context, events, amounts, posting, result.
4. `period/context/request/services.py`: `build_context` loads the CCNL,
   the level and the year rules into the `RunContext`.
5. `period/step/services.py`: `run_events` prices the events;
   `run_amounts` computes the amounts of the run.
6. `period/step/input/services.py`: `amounts_input` gathers what the
   amounts read into `_AmountsInput` (pay, days, state, facts).
7. `period/amount/services.py`: `_compute_amounts` computes, in order,
   contributions, TFR, taxable income, IRPEF and surtax.

## From there, by total

| Total | Function | Rules |
|---|---|---|
| Gross and pay items | `period/step/services.py` `run_events`, then the pay items of `compensation/` | CCNL tables of the level (`agreement/`), seniority (`seniority/`), extra months (`extra_month/`) |
| INPS contributions | `contribution/services.py` `run_contributions` | `contribution/rules.py`, rates of the year in `YearRules.inps` (tier by headcount in `contribution/headcount/rules.py`) |
| TFR accrual | `contribution/services.py` `tfr_accrual` | `severance/` (divisor, 0.50% IVS deduction, compensation in `severance/relief/services.py`) |
| Taxable income | `irpef/taxable/services.py` | Untaxed amounts in `withholding/agent/services.py` |
| IRPEF | `irpef/services.py` `withhold_irpef`, then `irpef/computation/services.py` `compute_tax` | Brackets (`irpef/rules.py`), art. 13 deduction (`irpef/deduction/rules.py`), net IRPEF (`irpef/net/rules.py`), credits (`tax_credit/`) |
| Surtaxes | `surtax/rules.py` `run_surtax` | Tables of `surtax/stage/rules.py`, conguaglio and acconto in `surtax/conguaglio/rules.py` |
| Net | `withholding/cap/services.py` `run_net` | The ledger entries the posting of `period/posting/services.py` wrote |
| Employer cost | `period/result/services.py` `assemble_result` | Employer contributions (the INAIL premium among them), TFR, funds and the other employer items of the ledger |

## Reading a decision

A result carries one `CalculationDecision` per capability it decided:
`capability`, `rule` and `rule_version` name the rule, `inputs` the values
it read, `reason_code` why the amount is what it is. Start from the
decision of the wrong total, then open the rule it names in the table
above. If a total has no decision, inspect its ledger entries and the
`run_events` or `run_amounts` breakpoint for that total.

For example, select the seniority decision of a regular run:

```python
from datetime import date

from ccnl_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput,
)
from ccnl_engine.inputs import Permanent

engine = PayrollEngine.bundled()
result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=1),
        payment_date=date(2026, 1, 28),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3",
            contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
    )
)
matches = [d for d in result.decisions if d.capability == "seniority"]
for decision in matches:
    print(decision.rule, decision.inputs)
```

Other decisions include `worker_category` (declared or fixed by level),
`seniority` (`not_applicable_by_contract`, `zero_confirmed`,
`increments_applied`, or `required_fact_missing`), and
`apprenticeship_scaling` (`percentage_applied`, with the scaled components).
`family_deductions` records `deductions_applied`, `no_deduction_due`,
`required_fact_missing`, or `estimated_income_at_conguaglio`. See
[Family deductions](fiscal-adjustments.md#family-deductions-art-12-tuir).
`bonus_pdr` records `substitute_tax_applied` or `annual_limit_reached`.
`fringe_benefit` records `within_threshold`, `above_threshold`, or
`above_threshold_retroactive` for each `FringeEvent`. See
[Fringe benefits](work-rules-taxed-events.md#fringe-benefits) and
[Substitute tax regimes](substitute-tax-regimes.md). Inspect `reason_code`
to tell an applied rule from a missing fact.
