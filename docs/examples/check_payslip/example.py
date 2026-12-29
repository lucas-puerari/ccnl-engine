"""Check a payslip: its printed totals next to those of the engine."""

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
