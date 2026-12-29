"""Turismo art. 225 and Federturismo art. 88, the ferie of a suspended day.

Turismo 2010 (PDF p. 183) and Industria turistica 2016 (PDF p. 106): "i giorni
lavorati - determinati in ventiseiesimi - relativi alle frazioni di mese non
interamente lavorato, daranno diritto alla maturazione di un ugual numero di
ventiseiesimi di un rateo" of ferie.  Our reading: each day of a leave that
suspends the accrual takes a twenty-sixth off the rateo, in February, of 24 days
from Monday to Saturday, as in July, of 27.

Twenty-six days a year are 26 / 12 = 2.1667 a month.  A day off leaves
26 / 12 x 25 / 26 = 2.0833; the first half of April, 13 of its 26 days, 1.0833;
the whole of April nothing.  An absence that does not suspend it leaves 2.1667.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from tests.knowledge.italian_payroll_engine.leave.unpaid_absence_cases import (
    HALF,
    MONTH,
    absent,
    accrued,
    month,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import AbsenceEvent

_FILES = [
    pytest.param(
        "turismo-federalberghi",
        "4",
        id="turismo-federalberghi",
        marks=pytest.mark.census("turismo-federalberghi"),
    ),
    pytest.param(
        "turismo-federalberghi-alberghi-minori",
        "4",
        id="turismo-federalberghi-alberghi-minori",
        marks=pytest.mark.census("turismo-federalberghi-alberghi-minori"),
    ),
    pytest.param(
        "industria-turistica-federturismo",
        "C2",
        id="industria-turistica-federturismo",
        marks=pytest.mark.census("industria-turistica-federturismo"),
    ),
]


def _ferie(ccnl_id: str, level: str, absence: AbsenceEvent) -> Decimal:
    """Return the days of ferie of the month of ``absence``.

    Returns:
        The days, to four decimals.
    """
    of = absence.event_date.month
    return accrued(month(ccnl_id, level, absence, of=of))["ferie"]


@pytest.mark.parametrize(("ccnl_id", "level"), _FILES)
def test_each_suspended_day_takes_a_twenty_sixth(ccnl_id: str, level: str) -> None:
    """A day costs the same in a short month and in a long one."""
    days = {
        "11 February": absent(11, 11, 8, month=2),
        "8 July": absent(8, 8, 8, month=7),
        "half April": HALF,
        "April": MONTH,
    }
    found = {
        name: _ferie(ccnl_id, level, replace(day, suspends_accrual=True))
        for name, day in days.items()
    }

    assert found == {
        "11 February": Decimal("2.0833"),
        "8 July": Decimal("2.0833"),
        "half April": Decimal("1.0833"),
        "April": Decimal(0),
    }
    assert _ferie(ccnl_id, level, days["11 February"]) == Decimal("2.1667")
