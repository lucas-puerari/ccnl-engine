"""Unionchimica art. 17, note (PDF p. 146): the maggiorazioni of the quadri.

"la retribuzione oraria, ai soli effetti del calcolo delle maggiorazioni di
cui all'art. 17, viene ottenuta dividendo per 165 la retribuzione mensile":
the hour stays a 175th (art. 24, p. 160).

Level H in March 2026: 3,168.51 a month.

- 2 night overtime hours (50%): 2 x 3168.51 / 175 = 36.2115 of hours and
  2 x 50% x 3168.51 / 165 = 19.2031 of maggiorazione: 55.41 (54.32 on 175).
- 8 holiday hours (50%): 8 x 18.10577 = 144.85 of hours and
  8 x 50% x 19.20309 = 76.81 of maggiorazione (72.42 on 175).

Level G, 2,973.58 a month, has one divisor: 2 x 2973.58 / 175 x 1.5 = 50.98.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.event.facade import HolidayWorkEvent
from ccnl_engine.events import OvertimeEvent, OvertimeKind
from ccnl_engine.ledger.models import AccountKind
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId
from ccnl_engine.working_time.hourly.base import HourlyBase
from ccnl_engine.working_time.hourly.components import premium_divisor
from ccnl_engine.working_time.supplement.models import HourlyBaseMethod

if TYPE_CHECKING:
    from ccnl_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_DAY = date(2026, 3, 12)
_REPO = bundled_repository()
_CCNL = "chimica-affini-pmi-unionchimica"


def _cash(level: str, *events: object) -> Decimal:
    result: PeriodResult = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 28),
            ccnl_id=_CCNL,
            level_code=level,
            opening_state=PeriodState.zero(),
            events=tuple(events),  # type: ignore[arg-type]
        ),
        repo=_REPO,
        resolver=bundled_policies(),
    )
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account == AccountKind.CASH_EARNINGS
        ),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("level", "paid"), [("H", "55.41"), ("G", "50.98")], ids=["quadro", "impiegato"]
)
def test_two_hours_of_night_overtime(level: str, paid: str) -> None:
    """The hours on 175; the 50% on 165 for the quadri alone."""
    event = OvertimeEvent(_DAY, Decimal(2), kind=OvertimeKind.NIGHT)

    assert _cash(level, event) - _cash(level) == Decimal(paid)


def test_eight_hours_of_a_holiday() -> None:
    """144.85 of hours and 76.81 of maggiorazione."""
    event = HolidayWorkEvent(_DAY, hours=Decimal(8))

    assert _cash("H", event) - _cash("H") == Decimal("221.66")


def test_the_divisor_of_the_maggiorazioni_by_level_and_day() -> None:
    """165 for H from its first day; none for G or without a level."""
    levels = {lv.code: lv for lv in _REPO.load_ccnl(_CCNL).levels}

    assert premium_divisor(levels["H"], _DAY) == Decimal(165)
    assert premium_divisor(levels["H"], date(2009, 12, 16)) is None
    assert premium_divisor(levels["G"], _DAY) is None
    assert premium_divisor(None, _DAY) is None


def test_the_base_of_a_maggiorazione_keeps_the_hour() -> None:
    """1,750 a month: 10 an hour, and 1750 / 140 = 12.50 for the premium."""
    hour = HourlyBase(
        Decimal(10), Decimal(1750), Decimal(175), HourlyBaseMethod.MINIMO_TABELLARE, ()
    )
    premium = hour.over(Decimal(140))

    assert hour.over(None) is hour
    assert hour.hour_rate == Decimal(10)
    assert (premium.rate, premium.divisor) == (Decimal("12.5"), Decimal(140))
    assert (premium.hour_rate, premium.hour_divisor) == (Decimal(10), Decimal(175))
