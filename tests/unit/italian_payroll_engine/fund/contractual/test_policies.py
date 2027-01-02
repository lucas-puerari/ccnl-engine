"""Calendar boundaries of the contractual fund contribution."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import AbsenceEvent, SicknessEpisode
from italian_payroll_engine.fund.contractual.policies import falls_short, worked_days
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


@pytest.mark.parametrize(
    ("end_day", "over", "short"),
    [(28, False, True), (29, False, False), (29, True, True), (30, True, False)],
)
def test_term_whose_anniversary_is_in_december(
    end_day: int, over: bool, short: bool
) -> None:
    """November 30 through December 29 is exactly one calendar month."""
    assert (
        falls_short(date(2026, 11, 30), date(2026, 12, end_day), 1, over=over) is short
    )


def test_worked_days_counts_december_and_excludes_both_sick_days() -> None:
    """December has 31 days; the two-day illness leaves 29 for the fund."""
    illness = SicknessEpisode("episode", date(2026, 12, 12), date(2026, 12, 13))
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                period_id=PeriodId(year=2026, month=12), events=(illness,)
            ),
            proration=SimpleNamespace(span=None),
        ),
    )
    assert worked_days(ctx) == 29


@pytest.mark.parametrize(("no_pay", "days"), [(False, 16), (None, 16), (True, 14)])
def test_fund_excludes_only_days_without_any_pay(
    no_pay: bool | None, days: int
) -> None:
    """CNCE: Dec 16-31 is 16 calendar days; subtract two unpaid days, not paid leave."""
    absence = AbsenceEvent(
        date(2026, 12, 21),
        Decimal(16),
        end_date=date(2026, 12, 22),
        working_days=2,
        no_pay_due=no_pay,
    )
    request = PeriodCalculationRequest(
        ccnl_id="edilizia-ance-impiegati",
        level_code="3",
        period_id=PeriodId(2026, 12),
        payment_date=date(2026, 12, 27),
        employer=EmployerProfile(headcount=Headcount(20)),
        employment_period=EmploymentPeriod(date(2026, 12, 16)),
        events=(absence,),
    )
    assert (
        worked_days(build_context(request, bundled_repository(), bundled_policies()))
        == days
    )
