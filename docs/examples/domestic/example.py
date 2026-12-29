"""Domestic work (CCNL colf): flat per-hour INPS, Cas.Sa.Colf, no withholding."""

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import ContributableHours, WeeklyHours
from italian_payroll_engine.inputs import Permanent

engine = PayrollEngine.bundled()

# Non-convivente domestic worker, level B, 25 h of a 40-hour week (the
# week of the non-convivente minimum), 108 hours in January
result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=1),
        payment_date=date(2026, 1, 28),
        employment=Employment(
            ccnl_id="lavoro-domestico-non-convivente",
            level_code="B",
            weekly_hours=WeeklyHours(Decimal(25)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(1)),
        facts=PeriodFacts(contributable_hours=ContributableHours(Decimal(108))),
    )
)

print(f"Period gross:         {result.period_gross}")
print(f"Period net:           {result.period_net}")
print(f"Period employer cost: {result.period_employer_cost}")

cb = result.contribution_breakdown
print(f"Employee INPS:        {cb.employee}")
print(f"Employer INPS:        {cb.employer}")

# Cas.Sa.Colf (CCNL art. 54 c. 2): 0.02 per hour withheld, 0.04 paid by the employer
assistance = next(
    d for d in result.decisions if d.capability == "assistance_contribution"
)
print(f"Cas.Sa.Colf worker:   {assistance.inputs['employee']}")
print(f"Cas.Sa.Colf employer: {assistance.inputs['employer']}")

# A household employer is not a withholding agent: net = gross - employee shares
skipped = [
    d.capability for d in result.decisions if d.reason_code == "not_withholding_agent"
]
print(f"Not withheld:         {', '.join(skipped)}")
