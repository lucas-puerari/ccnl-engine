"""Unionchimica art. 17 (PDF p. 140): the maggiorazioni of the quadri.

"Tali percentuali vanno applicate sulle quote orarie [...] calcolate secondo i
criteri previsti dall'art. 24": a 175th (p. 160), as for every other group.  The
165 of the note on p. 146 is of the Vetro, whose heading opens on p. 144.

Level H in March 2026: 3,168.51 a month.

- 2 night overtime hours (50%): 2 x 3168.51 / 175 x 1.5 = 54.32.
- 8 holiday hours (50%): 8 x 18.10577 = 144.85 of hours and 72.42 of
  maggiorazione.

Level G, 2,973.58 a month: 2 x 2973.58 / 175 x 1.5 = 50.98.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import HolidayWorkEvent
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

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
    ("level", "paid"), [("H", "54.32"), ("G", "50.98")], ids=["quadro", "impiegato"]
)
def test_two_hours_of_night_overtime(level: str, paid: str) -> None:
    """The hours and their 50% on 175, for the quadri too."""
    event = OvertimeEvent(_DAY, Decimal(2), kind=OvertimeKind.NIGHT)

    assert _cash(level, event) - _cash(level) == Decimal(paid)


def test_eight_hours_of_a_holiday() -> None:
    """144.85 of hours and 72.42 of maggiorazione."""
    event = HolidayWorkEvent(_DAY, hours=Decimal(8))

    assert _cash("H", event) - _cash("H") == Decimal("217.27")
