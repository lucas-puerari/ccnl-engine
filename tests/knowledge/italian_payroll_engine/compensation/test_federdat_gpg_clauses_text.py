"""Vigilanza FEDERDAT, guards: CCNL of 9 July 2026 (CNEL 245848, PDF pages).

The daily quota is the month over 26 and the hourly one over 173 (art. 127,
p. 65).  Level IV is paid 1,338.85 until June 2026 (art. 102 of the 2023 text,
p. 63), then 1,468.88.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    Rota,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("vigilanza-privata-federdat-gpg")

_CCNL = "vigilanza-privata-federdat-gpg"
_HIRED = date(2026, 1, 1)


def _run(
    level: str = "IV",
    month: int = 3,
    *events: WorkEvent,
    rota: Rota | None = None,
    ended: date | None = None,
    carried: tuple[LeaveBalance, ...] | None = None,
) -> PeriodResult:
    return regular_period(
        month=month,
        employment=Employment(
            ccnl_id=_CCNL,
            level_code=level,
            rota=rota,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(
                _HIRED,
                ended,
                TerminationCause.RESIGNATION if ended else None,
                just_cause=False if ended else None,
            ),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
        ),
        events=events,
        opening_state=fresh_tax_year(2026, leave_balances=carried) if carried else None,
    )


def _paid(result: PeriodResult, prefix: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.item_id.startswith(prefix)]


@pytest.mark.parametrize(
    ("level", "july", "december"),
    [
        ("Q", "2319.03", "2434.74"),
        ("I", "1992.60", "2086.89"),
        ("II", "1860.38", "1946.09"),
        ("III", "1651.31", "1723.31"),
        ("IV", "1468.88", "1528.88"),
        ("V", "1393.87", "1450.44"),
        ("VI", "1293.87", "1350.44"),
    ],
)
def test_the_minima_of_2026(level: str, july: str, december: str) -> None:
    """Art. 119 (p. 63): the table in force and the one of December 2026."""
    assert _paid(_run(level, 7), "base_salary") == [Decimal(july)]
    assert _paid(_run(level, 12), "base_salary") == [Decimal(december)]


def test_six_hours_on_a_holiday() -> None:
    """Artt. 91 and 128 a) (pp. 46, 65): the hours again, and 35% on them.

    July 2026: 1,468.88 / 173 x 6 = 50.94 and 35% of the six hours 17.83.
    """
    result = _run(
        "IV",
        7,
        HolidayWorkEvent(
            date(2026, 7, 14), hours=Decimal(6), kind=HolidayWorkKind.HOLIDAY
        ),
    )

    assert {
        i.item_id.split("_", 1)[1]: i.amount
        for i in result.pay_items
        if "_evt0" in i.item_id
    } == {"evt0": Decimal("17.83"), "evt0_hours": Decimal("50.94")}


@pytest.mark.parametrize(
    ("service", "paid"),
    [("road_zone_escort", "22.44"), ("fixed_watch_count_room", "16.72")],
    ids=["road-and-escort", "fixed-and-control-room"],
)
def test_four_nights(service: str, paid: str) -> None:
    """Art. 121 (p. 63): 5.61 or 4.18 a night, by the service."""
    night = NightShiftEvent(
        date(2026, 3, 10), hours=Decimal(8), shifts=4, service=service
    )

    assert _paid(_run("IV", 3, night), "2026-03-regular_evt0") == [Decimal(paid)]


@pytest.mark.parametrize(
    ("rota", "days", "paid"),
    [
        (Rota.FIVE_ONE, 25, "321.84"),
        (Rota.SIX_ONE_ONE, 23, "296.09"),
        (Rota.FIVE_TWO, 22, "283.22"),
    ],
    ids=["5+1", "6+1+1", "5+2"],
)
def test_the_ferie_of_three_months(rota: Rota, days: int, paid: str) -> None:
    """Art. 89 (pp. 45-46): 25, 23 or 22 days a year by the rota.

    Cashed out on leaving at 31 March: three twelfths of the days x 1,338.85
    / 26, two of them carried in from January and February.
    """
    carried = LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(2 * days), Decimal(0))
    result = _run(rota=rota, ended=date(2026, 3, 31), carried=(carried,))

    assert _paid(result, "leave_ferie") == [Decimal(paid)]


@pytest.mark.parametrize(
    ("hours", "days", "amount", "notice"),
    [
        ("6", 1, "0", False),
        ("7", 1, "0", False),
        ("7.01", 1, "15.45", False),
        ("24", 1, "15.45", False),
        ("24.01", 2, "30.90", False),
        (None, 1, "15.45", True),
    ],
    ids=[
        "six-hours",
        "contractual-day",
        "over-day",
        "24-hours",
        "over-24-hours",
        "unstated",
    ],
)
def test_mission_must_last_longer_than_the_contractual_day(
    hours: str | None, days: int, amount: str, notice: bool
) -> None:
    """Art. 100 p. 50: 1,338.85 x 30% / 26 = 15.45 per eligible day."""
    result = _run(
        "IV",
        3,
        TravelAllowanceEvent(
            event_date=date(2026, 3, 10),
            days=days,
            outside_municipality=True,
            meals_lodging="none",
            tfr_base="none",
            mission_hours=None if hours is None else Decimal(hours),
        ),
        rota=Rota.FIVE_ONE,
    )
    assert [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")] == [
        Decimal(amount)
    ]
    assert [
        i.blocks for i in result.issues if i.code == "travel_mission_duration_unstated"
    ] == ([False] if notice else [])
