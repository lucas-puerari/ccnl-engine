"""The Fondo TLC by the INPS sector of the employer and by date.

D.I. 4 agosto 2023 art. 7: every enterprise pays 0.45% (two thirds employer),
one outside the CIGO also 0.80% in place of the FIS and CIGS, on the
permanent workers and apprentices, not the dirigenti; D.I. 1 settembre 2026:
the 0.45% becomes 0.75% from February 2027.
"""

from __future__ import annotations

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
from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)


def _employee_inps(contract: Permanent | FixedTerm) -> Decimal:
    hired = date(2025, 1, 1)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id="telecomunicazioni-asstel",
                level_code="C1",
                contract_type=contract,
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(60), inps_sector=TaxSector.TERZIARIO
            ),
        )
    )
    (rate,) = (
        d.inputs["rate"] for d in result.decisions if d.capability == "inps_employee"
    )
    return Decimal(str(rate))


def test_a_fixed_term_loses_the_fis_share_and_pays_no_fund() -> None:
    """Terziario: 9.19% for the fixed term, 9.19% + 0.4167% for the permanent."""
    assert _employee_inps(FixedTerm()) == Decimal("0.0919")
    assert _employee_inps(Permanent()) == Decimal("0.0960666667")
