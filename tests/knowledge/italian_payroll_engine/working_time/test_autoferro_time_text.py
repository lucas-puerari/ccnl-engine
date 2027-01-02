"""Autoferrotranvieri: the hour, the premiums and the trasferta, March 2026.

AMT compilation.  Art. 15 of 1976 (PDF p. 9): the day is the month over 30 and
the hour the day over the daily hours, a sixth of the week: 39 hours give 195.
Art. 11 of 1980 (p. 29): overtime 10% and festive work 20%, on the hourly quota
with the ratei of the 13th and 14th (x 14 / 12).  Night work is 20% in rotating
shifts and 30% outside from 1 January 1984: the compilation still prints 10%
and 15%, the note closing art. 17 of the Testo unico (CNEL deposit 735) raises
them: "dal 10% al 20% [...] dal 15% al 30%".  Art. 20 c. 3 and 11 (pp. 10-11):
shares of the daily pay.  Art. 20/B (pp. 11-12): 13.27, 26.55 and 39.82.

Parameter 140: retribuzione normale 1,597.65.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    ShiftKind,
    ShiftWorkEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("autoferrotranvieri-internavigatori")

_DAY = date(2026, 3, 10)


def _run(
    event: WorkEvent,
    category: WorkerCategory = WorkerCategory.OPERAIO,
    subsector: str | None = None,
    month: int = 3,
    **worker: object,
) -> PeriodResult:
    return commercio_run(
        event,
        month=month,
        ccnl_id="autoferrotranvieri-internavigatori",
        level_code="140",
        category=category,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        employer=EmployerProfile(headcount=Headcount(80), subsector=subsector),
        **worker,  # type: ignore[arg-type]
    )


def _premium(result: PeriodResult, capability: str) -> Decimal:
    (decision,) = [
        d
        for d in result.decisions
        if d.capability == capability
        and d.reason_code in {"ccnl_supplement_applied", "ccnl_hourly_rate_derived"}
    ]
    assert decision.amount is not None
    return decision.amount


@pytest.mark.parametrize(
    ("week", "amount"),
    # 4 x 1,597.65 x 14 / 12 / 195 x 1.10, and / 185
    [(None, "42.06"), (37, "44.33")],
    ids=["39-hours", "37-hours"],
)
def test_the_hour_of_a_six_day_week(week: int | None, amount: str) -> None:
    """Art. 15: six days a week."""
    hours = None if week is None else WeeklyHours(Decimal(week))
    result = _run(
        OvertimeEvent(_DAY, Decimal(4)),
        full_time_weekly_hours=hours,
        weekly_hours=hours,
    )

    assert _premium(result, "overtime") == Decimal(amount)


@pytest.mark.parametrize(
    ("event", "capability", "amount"),
    [
        # 6 x 1,597.65 x 14 / 12 / 195 x 30% and x 20%
        (NightShiftEvent(_DAY, hours=Decimal(6)), "night_work", "17.21"),
        (
            ShiftWorkEvent(_DAY, hours=Decimal(6), kind=ShiftKind.NIGHT),
            "shift_work",
            "11.47",
        ),
        # 8 x 1,597.65 x 14 / 12 / 195 x 20%
        (
            HolidayWorkEvent(
                date(2026, 4, 6), hours=Decimal(8), kind=HolidayWorkKind.HOLIDAY
            ),
            "holiday_work",
            "15.29",
        ),
    ],
    ids=["night-outside-shifts", "night-in-shifts", "festive"],
)
def test_the_premiums_of_art_11(event: WorkEvent, capability: str, amount: str) -> None:
    """The percentage of the clause on the hour with the ratei."""
    result = _run(event, month=event.event_date.month)

    assert _premium(result, capability) == Decimal(amount)


def _trip(**facts: object) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        _DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        **facts,  # type: ignore[arg-type]
    )


@pytest.mark.parametrize(
    ("subsector", "hours", "night", "dormitory", "amount"),
    [
        (None, 10, False, False, "6.99"),
        (None, 13, True, False, "41.93"),
        (None, 13, True, True, "27.95"),
        ("ferrovie", 8, False, False, "23.29"),
        ("ferrovie", 8, True, True, "27.95"),
        ("navigazione", 9, True, False, "41.93"),
        ("navigazione", 9, True, True, "27.95"),
    ],
    ids=[
        "road-partial",
        "road-whole-night",
        "road-dormitory",
        "rail-whole",
        "rail-dormitory",
        "lake-whole-night",
        "lake-dormitory",
    ],
)
def test_the_diaria_of_the_day(
    subsector: str | None, hours: int, *, night: bool, dormitory: bool, amount: str
) -> None:
    """Art. 20 cc. 3 and 11 (pp. 10-11): the diaria and the overnight quota.

    At parametro 140, 50% of 1,397.65 / 30 plus 10% for "pernottazione con
    dormitorio" is 27.95, rather than 41.93 with the 40% for no dormitory.

    The amounts are frozen (2015 art. 30 A, p. 49): 1,597.65 leaves out the
    rises of 100 (2015), 90 (2022) and 60 euro (March 2025) at parametro 175,
    250 x 140 / 175 = 200.00.
    """
    lodging = {"company_dormitory": True} if dormitory else {}
    event = _trip(hours_away=Decimal(hours), overnight=night, **lodging)
    result = _run(event, subsector=subsector)

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(amount)]


@pytest.mark.parametrize(
    ("category", "fact", "hours", "amount"),
    [
        (WorkerCategory.IMPIEGATO, "mission_hours", 30, "39.82"),
        (WorkerCategory.OPERAIO, "hours_away", 10, "13.27"),
        (WorkerCategory.OPERAIO, "hours_away", 15, "26.55"),
        (WorkerCategory.OPERAIO, "hours_away", 22, "39.82"),
    ],
    ids=["impiegato", "one-third", "two-thirds", "whole"],
)
def test_the_trasferta_of_anav(
    category: WorkerCategory, fact: str, hours: int, amount: str
) -> None:
    """Art. 20/B: a clerk past 21 hours, the travelling staff by thirds."""
    event = _trip(overnight=False, **{fact: Decimal(hours)})
    result = _run(event, category, "anav")

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(amount)]
