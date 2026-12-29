"""Turismo art. 111 c. 9, the permits in an absence without pay.

2010 text (PDF p. 115) and agreement of 5 July 2024 (p. 40), page images: "I
permessi di cui sopra non maturano per i periodi di assenza del lavoratore senza
diritto alla retribuzione, eccezion fatta per i periodi di congedo per maternità,
per paternità e di congedo parentale."

Art. 225 c. 1 (p. 183) counts the month in part: "i giorni lavorati -
determinati in ventiseiesimi - relativi alle frazioni di mese non interamente
lavorato, daranno diritto alla maturazione di un ugual numero di ventiseiesimi
di un rateo di tredicesima, quattordicesima, ferie e permessi."

104 hours a year, 8.6667 a month.  April 2026 has 26 days from Monday to
Saturday: a day off leaves 25/26, 8.3333; Monday to Friday 21/26, 7.0000; the
first half of the month 13/26, 4.3333; the month nothing.  An hour leaves a day
worked.  C. 2 of art. 225: "Resta fermo quanto stabilito agli articoli 160 comma 3,
161 comma 5 e 111, comma 9", so the day absent matures nothing and the others do:
25/26 also in February, of 24 such days, and in July, of 27.

Level 4, hired in 2025, 1,660.69 (small hotels 1,653.98) over 172, the hours
left on 30 April: whole 83.68 (83.34), a strike 80.46 (80.13), half 41.84 (41.67).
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
    absent,
    accrued,
    month,
    paid,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

_HOTELS = [
    pytest.param(
        "turismo-federalberghi",
        id="turismo-federalberghi",
        marks=pytest.mark.census("turismo-federalberghi"),
    ),
    pytest.param(
        "turismo-federalberghi-alberghi-minori",
        id="turismo-federalberghi-alberghi-minori",
        marks=pytest.mark.census("turismo-federalberghi-alberghi-minori"),
    ),
]
_FERIE = Decimal("2.1667")


@pytest.mark.parametrize("ccnl", _HOTELS)
@pytest.mark.parametrize(
    ("event", "of", "hours"),
    [
        (MONTH, 4, "0.0000"),
        (HALF, 4, "4.3333"),
        (WEEK, 4, "7.0000"),
        (STRIKE, 4, "8.3333"),
        (HOUR, 4, "8.6667"),
        (PARENTAL, 4, "8.6667"),
        (absent(4, 4, 8, month=2), 2, "8.3333"),
        (absent(8, 8, 8, month=7), 7, "8.3333"),
    ],
    ids=["month", "half", "week", "strike", "hour", "parental", "february", "july"],
)
def test_the_permits_mature_on_the_days_worked(
    ccnl: str, event: WorkEvent, of: int, hours: str
) -> None:
    """The permits lose the days without pay; the ferie do not move."""
    result = month(ccnl, "4", event, of=of)

    assert accrued(result) == {"ferie": _FERIE, "rol": Decimal(hours)}


@pytest.mark.parametrize("ccnl", _HOTELS)
def test_the_permits_left_are_paid_without_the_days_lost(ccnl: str) -> None:
    """On 30 April the hours of the month are worth less after a strike."""
    end = date(2026, 4, 30)
    whole, strike, half = (
        paid(month(ccnl, "4", *events, ended=end))["rol"]
        for events in ((), (STRIKE,), (HALF,))
    )
    main = ccnl == "turismo-federalberghi"

    assert (whole, strike, half) == (
        (Decimal("83.68"), Decimal("80.46"), Decimal("41.84"))
        if main
        else (Decimal("83.34"), Decimal("80.13"), Decimal("41.67"))
    )
    assert "rol" not in paid(month(ccnl, "4", MONTH, ended=end))
