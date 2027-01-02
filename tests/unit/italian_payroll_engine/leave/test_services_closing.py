"""The run that ends the employment pays all the leave left."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.leave import services
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.types import present
from tests.integration.italian_payroll_engine.period.builders import period_request


@pytest.mark.parametrize(
    ("twelfths", "days", "amount"), [(36, "3", "132.74"), (37, "3.5", "154.86")]
)
def test_the_ferie_left_are_settled_at_the_end(
    twelfths: int, days: str, amount: str
) -> None:
    """Round up the residual to half days, each at the half-time €973.42 / 22."""
    bucket = LeaveBucket.FERIE
    event = LeaveTakenEvent(date(2026, 11, 6), bucket, Decimal(1))
    request = replace(
        period_request(
            month=11,
            ccnl="logistica-trasporto-confetra",
            level="3",
            weekly_hours=20,
            events=(event,),
        ),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        employment_period=EmploymentPeriod(date(2024, 1, 1), date(2026, 11, 28)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    opening = LeaveAccount((
        LeaveBalance(
            bucket,
            2025,
            Decimal(12),
            Decimal(0),
            hours_lots=((Decimal(12), Decimal(1)),),
        ),
        LeaveBalance(bucket, 2026, Decimal(twelfths), Decimal(0)),
    ))

    result = services._paid(
        ctx, opening, services.leave_terms(ctx), Decimal(0), lambda _: Decimal(0)
    )

    (item,) = present(result.settlement).items
    assert (item.quantity, item.amount) == (Decimal(days), Decimal(amount))
    assert result.account.unsettled() == ()
    # The day taken from the previous full-time year still pays its missing half.
    (hours,) = present(result.hours).items
    assert hours.amount == Decimal("44.25")
