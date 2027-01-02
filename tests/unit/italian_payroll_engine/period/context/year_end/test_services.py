"""The carried-hours adjustment uses the contractual December pay."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.context.year_end.services import bank_pay_change
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year


@pytest.mark.parametrize(
    ("bucket_year", "change"),
    [
        (2025, Decimal("1786.59") - Decimal("1823.56")),
        (2026, Decimal(0)),
        (None, Decimal(0)),
    ],
)
def test_logistica_bank_uses_december_pay_only_for_carried_hours(
    bucket_year: int | None, change: Decimal
) -> None:
    """Logistica art. 13 c. 9: use the December level 4 table for carried hours."""
    balances = (
        ()
        if bucket_year is None
        else (
            LeaveBalance(
                LeaveBucket.BANCA_ORE, bucket_year, Decimal("88.8"), Decimal(0)
            ),
        )
    )
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 5),
        payment_date=date(2026, 5, 27),
        ccnl_id="logistica-trasporto-confetra",
        level_code="4",
        employer=EmployerProfile(headcount=Headcount(50)),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        opening_state=fresh_tax_year(2026, leave_balances=balances),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    assert bank_pay_change(ctx) == change
