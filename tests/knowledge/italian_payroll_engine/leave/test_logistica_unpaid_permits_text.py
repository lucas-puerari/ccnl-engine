"""Logistica arts. 9 c. 14 and 11 c. 11, the permits in an absence without pay.

Testo unico of 25 September 2025, page images.  Art. 9 c. 14 (p. 28), 40 hours:
"saranno inoltre riproporzionati su base annua in rapporto alle assenze non
retribuite (assenze facoltative post-partum, aspettativa, ecc.)"; art. 11 c. 11
(p. 32), the 4.5 days of the travelling staff: "vengono riproporzionate su base
annua in rapporto alle assenze non retribuite (assenze facoltative post-partum,
aspettativa ecc.)".  Art. 14 (p. 40) has no such words for the 32 hours of the
abolished festivities.

April 2026 has 21 working days.  A month is worth 40 / 12 = 3.3333 hours and 4.5
/ 12 = 0.3750 days:

- the month without pay, the parental leave too: nothing;
- the first half, ten working days: 11/21, 1.7460 hours and 0.1964 days;
- five days: 16/21, 2.5397 and 0.2857;
- a strike, a day: 20/21, 3.1746 and 0.3571;
- an hour of a week of 39 hours, 7.8 a day: 1 - 1 / 7.8 / 21, 3.3130 and 0.3727.

Hired in 2025, on 30 April: level 3, 1,946.84 / 168 = 11.5883 an hour, 38.63
whole and 36.79 after the strike; C3, 2,021.61 / 22 = 91.8914 a day, 34.46 and
32.82.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from tests.knowledge.italian_payroll_engine.leave.unpaid_absence_cases import (
    HALF,
    HOUR,
    MONTH,
    PARENTAL,
    STRIKE,
    WEEK,
    accrued,
    month,
    paid,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

_FESTIVITIES = Decimal("2.6667")
_END = date(2026, 4, 30)


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.parametrize(
    ("event", "hours"),
    [
        (MONTH, "0.0000"),
        (PARENTAL, "0.0000"),
        (HALF, "1.7460"),
        (WEEK, "2.5397"),
        (STRIKE, "3.1746"),
        (HOUR, "3.3130"),
    ],
    ids=["month", "parental", "half", "week", "strike", "hour"],
)
def test_the_forty_hours_follow_the_unpaid_absences(
    event: WorkEvent, hours: str
) -> None:
    """The share of the working days leaves the 40 hours alone."""
    found = accrued(month("logistica-trasporto-confetra", "3", event))

    assert (found["rol"], found["ex_festivita"]) == (Decimal(hours), _FESTIVITIES)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@pytest.mark.parametrize(
    ("event", "days"),
    [
        (MONTH, "0.0000"),
        (PARENTAL, "0.0000"),
        (HALF, "0.1964"),
        (WEEK, "0.2857"),
        (STRIKE, "0.3571"),
        (HOUR, "0.3727"),
    ],
    ids=["month", "parental", "half", "week", "strike", "hour"],
)
def test_the_days_of_the_drivers_follow_the_unpaid_absences(
    event: WorkEvent, days: str
) -> None:
    """The share of the working days leaves the 4.5 days alone."""
    found = accrued(month("logistica-trasporto-confetra-viaggiante", "C3", event))

    assert found["giornate_permesso"] == Decimal(days)
    assert found["ex_festivita"] == _FESTIVITIES


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_hours_left_are_paid_without_the_strike() -> None:
    """38.63 whole, 36.79 after a strike."""
    ccnl = "logistica-trasporto-confetra"

    assert paid(month(ccnl, "3", ended=_END))["rol"] == Decimal("38.63")
    assert paid(month(ccnl, "3", STRIKE, ended=_END))["rol"] == Decimal("36.79")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_days_left_are_paid_without_the_strike() -> None:
    """34.46 whole, 32.82 after a strike."""
    ccnl, key = "logistica-trasporto-confetra-viaggiante", "giornate_permesso"

    assert paid(month(ccnl, "C3", ended=_END))[key] == Decimal("34.46")
    assert paid(month(ccnl, "C3", STRIKE, ended=_END))[key] == Decimal("32.82")
