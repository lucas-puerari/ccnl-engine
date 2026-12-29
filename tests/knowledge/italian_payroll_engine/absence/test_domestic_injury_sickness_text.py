"""The sick pay and the injury days of the three domestic work files.

CCNL lavoro domestico of 28 October 2025, art. 27 cc. 7 and 9 and art. 29
cc. 6 and 7.  "Giorni di calendario" are thirtieths of the month
(chiarimento a verbale 2).  Level BS in cash: 1053.39 a month live-in,
737.39 live-in of art. 14 c. 2, 1291.33 non convivente.  The value of board
and lodging, 6.66 a day, is stated apart with ``BoardLodgingEvent``.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    BoardLodgingEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

_LIVE_IN = "lavoro-domestico-convivente"
_REDUCED = "lavoro-domestico-convivente-orario-ridotto"
_HOURLY = "lavoro-domestico-non-convivente"
_INJURY = WorkInjuryEvent(date(2026, 3, 10), date(2026, 3, 20))


def _march(ccnl_id: str, hired: date, *events: WorkEvent) -> PeriodResult:
    return domestic_month(
        ccnl_id,
        "BS",
        3,
        *events,
        period=EmploymentPeriod(hired),
        seniority=SeniorityFact(0, date(2026, 1, 1), SenioritySource.PAYSLIP),
    )


def _items(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


@pytest.mark.parametrize(
    ("ccnl_id", "deducted", "paid"),
    [
        (_LIVE_IN, "351.13", "105.34"),
        (_REDUCED, "245.80", "73.74"),
        (_HOURLY, "430.44", "129.13"),
    ],
)
def test_the_three_days_after_the_injury_are_paid_in_full(
    ccnl_id: str, deducted: str, paid: str
) -> None:
    """Hurt on 10 March, away to the 20th: ten days deducted, three paid.

    1053.39 x 10 / 30 = 351.13 and x 3 / 30 = 105.34.  From the fourth day
    INAIL pays the worker: the payslip advances nothing.
    """
    result = _march(ccnl_id, date(2023, 1, 1), _INJURY)

    assert _items(result, "absence_deduction") == [Decimal(deducted)]
    assert [
        i.amount
        for i in result.pay_items
        if "_evt" in i.item_id and i.kind != "absence_deduction"
    ] == [Decimal(paid)]


@pytest.mark.parametrize("ccnl_id", [_LIVE_IN, _REDUCED])
@pytest.mark.parametrize(
    "absence",
    [_INJURY, SicknessEpisode("A", date(2026, 3, 10), date(2026, 3, 20))],
    ids=["injury", "sickness"],
)
def test_the_days_outside_hospital_and_the_household_add_the_board(
    ccnl_id: str, absence: WorkEvent
) -> None:
    """Arts. 27 c. 9 and 29 c. 7: five days at home, 5 x 6.66 = 33.30."""
    hired = date(2023, 1, 1)
    board = BoardLodgingEvent(date(2026, 3, 10), 5)
    away = _march(ccnl_id, hired, absence, board)

    assert away.period_gross - _march(ccnl_id, hired, absence).period_gross == (
        Decimal("33.30")
    )


@pytest.mark.parametrize(
    ("ccnl_id", "months", "half", "full"),
    [
        (_LIVE_IN, 3, "52.67", "175.56"),
        (_LIVE_IN, 12, "52.67", "245.79"),
        (_LIVE_IN, 36, "54.78", "438.22"),
        (_REDUCED, 3, "36.87", "122.90"),
        (_REDUCED, 12, "36.87", "172.06"),
        (_REDUCED, 36, "38.35", "306.76"),
        (_HOURLY, 3, "64.57", "215.22"),
        (_HOURLY, 12, "64.57", "301.31"),
        (_HOURLY, 36, "67.15", "537.20"),
    ],
)
def test_the_paid_days_of_a_sickness_grow_with_the_service(
    ccnl_id: str, months: int, half: str, full: str
) -> None:
    """Sick 2-21 March: three days at half pay, then in full up to the limit.

    8 days up to six months of service, 10 up to two years, 15 beyond:
    1053.39 / 30 x 3 x 50% = 52.67, then x 5 = 175.56 and x 7 = 245.79.  At
    36 months one step of 42.14 joins the pay and each part of it is rounded
    on the days so far: 15 days 526.70 + 21.07 = 547.77, less the first three
    105.34 + 4.21 = 109.55, are 438.22; half of 109.55 is 54.78.
    """
    hired = {3: date(2025, 12, 1), 12: date(2025, 3, 1), 36: date(2023, 3, 1)}
    sick = SicknessEpisode("A", date(2026, 3, 2), date(2026, 3, 21))
    result = domestic_month(
        ccnl_id,
        "BS",
        3,
        sick,
        period=EmploymentPeriod(hired[months]),
        seniority=SeniorityFact(months, date(2026, 3, 1), SenioritySource.PAYSLIP),
    )

    assert sorted(_items(result, "sickness_item")) == [Decimal(half), Decimal(full)]
