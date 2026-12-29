"""School 2025-2027 signed agreement, Art. 7 cc. 1-3, p. 5.

ATA with qualifying 2025-26 service receives EUR 110 in January 2027;
a half-time worker receives 110 x 18/36 = EUR 55. The 2024
Art. 16 p. 24 names no payment month and has no installment here.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def _run(roles: frozenset[str] | None, hours: Decimal | None = None) -> PeriodResult:
    hired = date(2025, 9, 1)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, 1),
            payment_date=date(2027, 1, 27),
            employment=Employment(
                ccnl_id="istruzione-ricerca-aran",
                roles=roles,
                level_code="COLLABORATORE_SCOLASTICO",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(hours) if hours is not None else None,
                full_time_weekly_hours=WeeklyHours(Decimal(36)),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), legacy_section_applicable=False
            ),
        )
    )


def _amount(result: PeriodResult) -> Decimal:
    return sum(
        (
            decision.amount or Decimal(0)
            for decision in result.decisions
            if decision.reason_code == "contractual_una_tantum"
        ),
        Decimal(0),
    )


def test_eligible_ata_and_half_time() -> None:
    """Art. 7 p. 5: EUR 110 full-time; EUR 110 x 18/36 = EUR 55."""
    role = frozenset({"ata_service_2025_26_eligible"})
    full = _run(role)
    assert _amount(full) == Decimal("110.00")
    assert not any(i.code == "una_tantum_hire_share_unstated" for i in full.issues)
    assert _amount(_run(role, Decimal(18))) == Decimal("55.00")


@pytest.mark.parametrize("roles", [None, frozenset(), frozenset({"other"})])
def test_undeclared_past_service_pays_nothing(roles: frozenset[str] | None) -> None:
    """Art. 7 cc. 1-2 p. 5: no assertion of historical service, no EUR 110."""
    result = _run(roles)
    assert _amount(result) == Decimal(0)
    assert any(i.code == "una_tantum_required_role_missing" for i in result.issues)
