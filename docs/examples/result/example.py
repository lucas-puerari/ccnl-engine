"""Payroll result fields: gross, net, contributions, pay items."""

from datetime import date

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import Permanent

engine = PayrollEngine.bundled()

result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=6),
        payment_date=date(2026, 6, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(100)),
    )
)

print(f"Period gross:         {result.period_gross}")
print(f"Period net:           {result.period_net}")
print(f"Employer cost:        {result.period_employer_cost}")

cb = result.contribution_breakdown
print(f"Employee INPS:        {cb.employee}")
print(f"Employer INPS:        {cb.employer}")

tc = result.tax_computation
print(f"IRPEF withheld:       {tc.ordinary_tax}")
print(f"Trattamento integr.:  {tc.trattamento_integrativo}")
for comp in tc.components:
    print(f"  {comp.name}: {comp.amount} ({comp.fonte})")

for item in result.pay_items:
    print(f"  {item.kind}: {item.amount}")
