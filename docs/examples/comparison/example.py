"""Comparison: the totals of a run next to another payroll's payslip."""

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    InvalidInputError,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import Permanent
from italian_payroll_engine.results import compare_totals

engine = PayrollEngine.bundled()

result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=1),
        payment_date=date(2026, 1, 27),
        employment=Employment(
            ccnl_id="commercio-confcommercio",
            level_code="4",
            contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
    )
)

# The totals the other payroll printed on its payslip, by name of TOTALS.
provider = {"gross": Decimal("1781.68"), "net": Decimal("1527.84")}
comparison = compare_totals(result, provider)

for d in comparison.differences:
    status = "within tolerance" if d.within_tolerance else "outside tolerance"
    print(f"{d.total}: engine {d.engine}, provider {d.expected}, {status}")
print(f"Not compared: {', '.join(comparison.not_compared) or 'none'}")
# Within tolerance covers only the totals supplied above.
print(f"Matches:      {comparison.matches}")
# A match says nothing about payability: read it, and the blockers, apart.
print(f"Payable:      {comparison.payable}")
codes = sorted({str(b.code) for b in result.blockers})
print(f"Blockers:     {', '.join(codes) or 'none'}")

# A row whose columns were all dropped is rejected, not a vacuous match.
try:
    compare_totals(result, {})
except InvalidInputError as error:
    print(f"Empty row:    rejected ({error.field})")
