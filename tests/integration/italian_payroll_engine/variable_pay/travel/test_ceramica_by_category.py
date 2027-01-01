"""Hand oracle: the Ceramica trasferta, by worker category.

Art. 42: the operai 25% of the daily retribuzione di fatto (20% after a
month away), the impiegati 15% of the daily pay of minimo and IPO, when the
absence exceeds 24 hours (a mission of two days or more); none to an
impiegato travelling as a habit.  Level E1, March 2026: 1,701.12 + IPO
79.64 = 1,780.76 a month.

- operaio: 1,780.76 x 25% / 26 = 445.19 / 26 = 17.1227 -> 17.12;
- operaio over a month: 17.12 x 0.80 = 13.696 -> 13.70;
- impiegato: 1,780.76 x 15% / 26 = 267.114 / 26 = 10.2736 -> 10.27;
- a mission of one day: none; an impiegato travelling as a habit: none;
- operaio, 3 hours of travel outside the schedule (c): 50% of the hourly
  pay on the CCNL hourly base, 1,780.76 / 173 = 10.2934; 3 x 50% x 10.2934
  = 15.44, with the daily 17.12: 32.56; on a one-day mission the hours
  alone, 15.44; an impiegato is paid no hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_DAY = date(2026, 3, 10)


def _daily(
    category: WorkerCategory | None,
    days: int = 3,
    *,
    over_month: bool = False,
    habitual: bool = False,
) -> object:
    result = _result(category, days, over_month=over_month, habitual=habitual)
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    return decision.inputs["daily_amount"]


def _result(
    category: WorkerCategory | None,
    days: int = 3,
    *,
    over_month: bool = False,
    habitual: bool = False,
    hours: Decimal = Decimal(0),
) -> PeriodResult:
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        mission_days=days,
        mission_over_month=over_month,
        habitual_travel=habitual,
        tfr_base="none",
        travel_hours=hours,
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="ceramica-industria-confindustria",
        level_code="E1",
        category=category,
        opening_state=PeriodState.zero(),
        events=(event,),
    )
    return calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )


def _travel_item(result: PeriodResult) -> Decimal:
    (item,) = (i for i in result.pay_items if i.kind == "travel_allowance_item")
    amount: Decimal = item.amount
    return amount


@pytest.mark.parametrize(
    ("category", "days", "over_month", "habitual", "daily"),
    [
        (WorkerCategory.OPERAIO, 3, False, False, "17.12"),
        (WorkerCategory.OPERAIO, 3, True, False, "13.70"),
        (WorkerCategory.IMPIEGATO, 3, False, False, "10.27"),
        (WorkerCategory.OPERAIO, 1, False, False, "0"),
        (WorkerCategory.IMPIEGATO, 3, False, True, "0"),
    ],
    ids=["operaio", "operaio-month", "impiegato", "one-day", "habitual"],
)
def test_the_share_of_the_category(
    category: WorkerCategory, days: int, over_month: bool, habitual: bool, daily: str
) -> None:
    """The allowance of the worker's category."""
    assert _daily(category, days, over_month=over_month, habitual=habitual) == Decimal(
        daily
    )


def test_the_category_is_required() -> None:
    """Without the category the run cannot choose the allowance."""
    with pytest.raises(MissingRuleError, match="by category"):
        _daily(None)


def test_operaio_travel_hours_at_half_the_hourly_pay() -> None:
    """Art. 42 point 1 c): 50% of the hourly pay for each hour of travel."""
    hours = _result(WorkerCategory.OPERAIO, hours=Decimal(3))
    none = _result(WorkerCategory.OPERAIO)
    assert _travel_item(hours) == Decimal("32.56")
    assert _travel_item(none) == Decimal("17.12")
    impiegato = _result(WorkerCategory.IMPIEGATO, hours=Decimal(3))
    assert _travel_item(impiegato) == Decimal("10.27")


def test_operaio_travel_hours_on_a_one_day_mission() -> None:
    """The 24-hour condition follows d): a day trip pays the hours alone."""
    day = _result(WorkerCategory.OPERAIO, 1, hours=Decimal(3))
    assert _travel_item(day) == Decimal("15.44")


def test_operaio_travel_hours_not_stated_raise_a_notice() -> None:
    """The CCNL pays the hours: the allowance is paid with a notice on them."""
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        mission_days=3,
        tfr_base="none",
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="ceramica-industria-confindustria",
        level_code="E1",
        category=WorkerCategory.OPERAIO,
        opening_state=PeriodState.zero(),
        events=(event,),
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    notices = [i for i in result.issues if i.code == "travel_hours_unstated"]
    assert [i.blocks for i in notices] == [False]
