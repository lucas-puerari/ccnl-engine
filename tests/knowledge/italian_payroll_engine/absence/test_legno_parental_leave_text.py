"""Legno arredamento, art. 43 (renewal of 2026, PDF p. 36): the parental leave.

"Una integrazione a carico dell'azienda pari al 30% della retribuzione [...]
utilizzabile fino al sesto anno di vita del bambino"; with the indemnity of INPS
it "non potrà superare il 100% della retribuzione".

AS1 in September 2026: 2,257.04 / 30 = 75.23 a day, 30% of it 22.57.  The day of
INPS holds the rateo of the 13th: 2,257.04 x 13 / 12 / 30 = 81.50.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    LeaveHours,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from tests.knowledge.italian_payroll_engine.legno_cases import month

pytestmark = pytest.mark.census("legno-arredamento-federlegno")

_FROM, _TO = date(2026, 9, 7), date(2026, 9, 16)
_NOT_MODELLED = "insured_absence_ccnl_not_modelled"


def _firm(
    event: ParentalLeaveEvent | HourlyParentalLeaveEvent, when: int = 9
) -> tuple[Decimal, bool]:
    result = month("AS1", (2026, when), event)
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_intg")]
    return sum(paid, Decimal(0)), _NOT_MODELLED in [i.code for i in result.issues]


@pytest.mark.parametrize(
    ("born", "ended", "amount"),
    [
        pytest.param(date(2022, 6, 1), date(2022, 9, 1), "225.70", id="inps-30"),
        pytest.param(date(2026, 2, 1), date(2026, 5, 1), "100.31", id="inps-80"),
        pytest.param(date(2020, 9, 12), date(2020, 12, 12), "112.85", id="birthday"),
        pytest.param(date(2020, 9, 7), date(2020, 12, 7), "0", id="six-years"),
    ],
)
def test_ten_days_of_leave(born: date, ended: date, amount: str) -> None:
    """Ten days from 7 September 2026.

    INPS at 30%: 10 x 22.5704 = 225.70.  INPS at 80%: 65.2034 a day, so the firm
    adds 75.2347 - 65.2034 = 10.0313, 100.31.  Six years on the 12th: the five
    days before, 112.85.  Six years on the 7th: nothing.
    """
    leave = ParentalLeaveEvent(
        _FROM, _TO, born, ParentalLeaveTaken(0, 0, 0), protection_ended_on=ended
    )

    assert _firm(leave) == (Decimal(amount), False)


def test_half_days_by_the_hour() -> None:
    """Two half days of four hours: 22.57."""
    leave = HourlyParentalLeaveEvent(
        (LeaveHours(_FROM, Decimal(4)), LeaveHours(date(2026, 9, 8), Decimal(4))),
        date(2022, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(8),
        protection_ended_on=date(2022, 9, 1),
    )

    assert _firm(leave) == (Decimal("22.57"), False)


def test_the_leave_before_the_signature_is_reported() -> None:
    """Text of 2020 (p. 48): 30% in the three months after the compulsory leave.

    The engine does not hold that clause: nothing is added and the run says so.
    """
    leave = ParentalLeaveEvent(
        date(2026, 6, 8),
        date(2026, 6, 12),
        date(2022, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        protection_ended_on=date(2022, 9, 1),
    )

    assert _firm(leave, 6) == (Decimal(0), True)
