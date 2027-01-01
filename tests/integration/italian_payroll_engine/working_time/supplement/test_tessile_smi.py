"""Hand oracle: overtime and night work of the Tessile SMI.

Testo coordinato of 31 January 2022 (CNEL 187819), art. 36: the hourly
pay over 173, daytime overtime 35% for the first 5 weekly hours, 45% past
them; art. 39: night work in general 44%, 45.5% for a worker stably on the
night shift.  Level 3, March 2026: 1,853.17 / 173 = 10.7120 an hour.
4 overtime hours after 40 weekly hours worked: 4 x 10.7120 x 1.35 = 57.84;
after 43: 2 x 1.35 + 2 x 1.45 = 59.99 (the 45% tier starts past 45 hours).
8 night hours: 37.71, or 38.99 at 45.5%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import NightShiftEvent, OvertimeEvent

_DAY = date(2026, 3, 10)
_LEVEL = ("tessile-smi", "3")


def _amount(result: object, capability: str) -> Decimal | None:
    decisions = result.decisions  # type: ignore[attr-defined]
    (decision,) = (
        d for d in decisions if d.capability == capability and d.inputs.get("band_code")
    )
    amount: Decimal | None = decision.amount
    return amount


@pytest.mark.census("tessile-smi")
@pytest.mark.parametrize(("before", "amount"), [("40", "57.84"), ("43", "59.99")])
def test_daytime_overtime_rises_past_five_weekly_hours(
    before: str, amount: str
) -> None:
    """35% on the first 5 weekly hours, 45% on the next."""
    event = OvertimeEvent(_DAY, Decimal(4), weekly_hours_before=Decimal(before))
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id=_LEVEL[0],
        level_code=_LEVEL[1],
        opening_state=PeriodState.zero(),
        events=(event,),
        roles=frozenset(),
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    assert _amount(result, "overtime") == Decimal(amount)


def _night(roles: frozenset[str]) -> Decimal | None:
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id=_LEVEL[0],
        level_code=_LEVEL[1],
        opening_state=PeriodState.zero(),
        events=(NightShiftEvent(_DAY, hours=Decimal(8)),),
        roles=roles,
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    return _amount(result, "night_work")


@pytest.mark.census("tessile-smi")
@pytest.mark.parametrize(
    ("roles", "amount"),
    [(frozenset(), "37.71"), (frozenset({"permanent_night"}), "38.99")],
)
def test_night_work_by_the_assignment_to_the_night_shift(
    roles: frozenset[str], amount: str
) -> None:
    """44% in general, 45.5% for a worker stably on the night shift."""
    assert _night(roles) == Decimal(amount)
