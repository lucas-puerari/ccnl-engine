"""Impianti e attività sportive, CCNL 2024-2026: hours, notice and injury.

- arts. 64 and 120: the hour is the monthly pay over 173 for 40 hours a week
  and over 195 for 45.  Level II, March 2026, 1,770.74: eight night hours at
  10% (art. 84) are 8.19 on 173 and 7.26 on 195;
- art. 79: the hours worked on a holiday are paid as holiday overtime, art.
  83: the hour and 30% of it, the pay of the day staying in the month: eight
  hours, 81.88 + 24.57 = 106.45;
- art. 83: 15% from the 41st to the 48th hour of the week: after 40 hours,
  four hours are 4 x 1.15 x 1,770.74 / 173 = 47.08;
- art. 129: calendar days of notice from the 1st or the 16th, and art. 130:
  the pay with the rateo of the 13th.  Dismissed on 31 March 2026: level I
  up to five years, 60 days, 1,949.15 x 13/12 x 2 = 4,223.16; level IV, 20
  days, 1,476.82 x 13/12 x 2/3 = 1,066.59; over ten years (hired in January
  2016, after the superminimo of art. 116 lett. b), level I, 120 days,
  8,446.32;
- art. 105 (pp. 84-85): the integration reaches, with INAIL, 60% of the net
  daily pay on the waiting days, then 90%, 80% for an apprentice.  Art. 106:
  the daily quota by the criteria of INPS and INAIL; art. 119: over 26.
  A V apprentice paid as VI, 1,310.16, injured from Thursday 5 to Saturday
  14 March, so every indemnified day is a paid one (9-14 March): waiting
  days, the paid 6 and 7 March, 60% x 2 x 50.3908 = 60.47; INAIL 60% of
  1,310.16 / 173 x 40 / 6 x 13 / 12 for 6 days, 196.90; 80% x 6 x 50.3908 =
  241.88 less 196.90 grossed by the 6.4067% the apprentice pays (5.84%,
  0.30% CIGS, a third of the 0.80% FIS): the six days are 302.34 in cents,
  80% less 196.90 / 0.935933 = 31.49.  A VI worker: 90% less 196.90 /
  0.902433 (9.7567%): 53.92.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    NightShiftEvent,
    NoticeIndemnityEvent,
    OvertimeEvent,
    WorkEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("impianti-sportivi-sport")

_CCNL = "impianti-sportivi-sport"


def _month(level: str, week: int, events: tuple[WorkEvent, ...]) -> PeriodResult:
    hours = WeeklyHours(Decimal(week))
    return run(
        "regular",
        3,
        ccnl=_CCNL,
        events=events,
        employment={
            "level_code": level,
            "weekly_hours": hours,
            "full_time_weekly_hours": hours,
        },
    )


def _added(event: WorkEvent, week: int = 40) -> Decimal:
    plain, worked = (_month("II", week, events) for events in ((), (event,)))
    return worked.period_gross - plain.period_gross


@pytest.mark.parametrize(
    ("week", "amount"), [(40, "8.19"), (45, "7.26")], ids=["173", "195"]
)
def test_eight_night_hours_by_the_divisor_of_the_week(week: int, amount: str) -> None:
    """Arts. 64, 84 and 120: 10% of the hour."""
    event = NightShiftEvent(date(2026, 3, 10), hours=Decimal(8))
    assert _added(event, week) == Decimal(amount)


def test_eight_hours_worked_on_a_holiday() -> None:
    """Arts. 79 and 83: the hours and 30% of them."""
    event = HolidayWorkEvent(date(2026, 3, 8), hours=Decimal(8))
    assert _added(event) == Decimal("106.45")


def test_four_hours_of_overtime_within_the_48th() -> None:
    """Art. 83: 15% from the 41st weekly hour."""
    event = OvertimeEvent(
        date(2026, 3, 13), Decimal(4), weekly_hours_before=Decimal(40)
    )
    assert _added(event) == Decimal("47.08")


@pytest.mark.parametrize(
    ("level", "hired", "amount"),
    [
        ("I", date(2025, 1, 1), "4223.16"),
        ("IV", date(2025, 1, 1), "1066.59"),
        ("I", date(2016, 1, 1), "8446.32"),
    ],
    ids=["first_up_to_5", "fourth_up_to_5", "first_over_10"],
)
def test_the_notice_not_given(level: str, hired: date, amount: str) -> None:
    """Arts. 129 and 130: the days of the band with the rateo of the 13th."""
    result = run(
        "regular",
        3,
        ccnl=_CCNL,
        hired=hired,
        ended=date(2026, 3, 31),
        employment={"level_code": level},
        events=(NoticeIndemnityEvent(date(2026, 3, 31)),),
    )
    assert [
        i.amount for i in result.pay_items if i.kind == "notice_indemnity_item"
    ] == [Decimal(amount)]


@pytest.mark.parametrize(
    ("level", "contract", "top_up"),
    [
        ("V", Apprentice(0, "apprendistato_V_36mesi_semplificato"), "31.49"),
        ("VI", Permanent(), "53.92"),
    ],
    ids=["apprentice", "qualified"],
)
def test_the_injury_top_up(
    level: str, contract: Apprentice | Permanent, top_up: str
) -> None:
    """Art. 105: 60% on the waiting days, then 80% or 90% less INAIL."""
    result = run(
        "regular",
        3,
        ccnl=_CCNL,
        events=(WorkInjuryEvent(date(2026, 3, 5), date(2026, 3, 14)),),
        employment={
            "level_code": level,
            "category": WorkerCategory.IMPIEGATO,
            "contract_type": contract,
        },
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert (
        decision.inputs["carenza"],
        decision.inputs["indemnity"],
        decision.inputs["integration"],
    ) == (Decimal("60.47"), Decimal("196.90"), Decimal(top_up))
