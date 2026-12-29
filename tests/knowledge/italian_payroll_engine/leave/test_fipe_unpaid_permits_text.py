"""Pubblici Esercizi art. 114 cc. 13-14, the permits in an absence without pay.

2018 text (PDF p. 95) and renewal of 5 June 2024 (p. 15), page images: "I
permessi di cui sopra non maturano per i periodi di assenza del lavoratore senza
diritto alla retribuzione. Tuttavia i periodi di congedo per maternità, per
paternità e di congedo parentale sono utili ai fini della maturazione."  C. 13:
"le frazioni di mese saranno cumulate [...] un rateo mensile per ogni trenta
giorni di calendario, nonché per la eventuale frazione residua pari o superiore a
quindici giorni. La frazione inferiore ai quindici giorni non verrà riconosciuta."

A rateo is 72 / 12 = 6 hours and 32 / 12 = 2.6667 of ex festività.  April 2026
off whole matures none; with fifteen days or more left the rateo is whole.  In
the year the days add up: April with 15 (one rateo), May less a day, 30 (45, two)
and June less twelve, 18 (63, two still): the third month gives nothing.

Level 4, hired in 2010, 1,784.88 over 172 on 30 April: 62.26 and 27.67 hours
left, nothing after a month without pay.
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

_FILES = [
    pytest.param(
        "pubblici-esercizi-fipe-angem",
        id="pubblici-esercizi-fipe-angem",
        marks=pytest.mark.census("pubblici-esercizi-fipe-angem"),
    ),
    pytest.param(
        "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
        id="pubblici-esercizi-fipe-angem-ristorazione-collettiva",
        marks=pytest.mark.census(
            "pubblici-esercizi-fipe-angem-ristorazione-collettiva"
        ),
    ),
]
_HIRED = date(2010, 1, 1)
_FERIE = Decimal("2.1667")


@pytest.mark.parametrize("ccnl", _FILES)
@pytest.mark.parametrize(
    ("event", "rateos"),
    [(MONTH, 0), (HALF, 1), (WEEK, 1), (STRIKE, 1), (HOUR, 1), (PARENTAL, 1)],
    ids=["month", "half", "week", "strike", "hour", "parental"],
)
def test_the_days_without_pay_leave_the_month(
    ccnl: str, event: WorkEvent, rateos: int
) -> None:
    """Fifteen days left keep the rateo; the ferie do not move."""
    result = month(ccnl, "4", event, hired=_HIRED)

    assert accrued(result) == {
        "ferie": _FERIE,
        "rol": rateos * Decimal("6.0000"),
        "ex_festivita": rateos * Decimal("2.6667"),
    }


@pytest.mark.parametrize("ccnl", _FILES)
def test_the_days_left_add_up_in_the_year(ccnl: str) -> None:
    """15, 45 and 63 days are one, two and two rateos; the ferie three."""
    april = month(ccnl, "4", HALF, hired=_HIRED)
    may = month(
        ccnl,
        "4",
        absent(6, 6, 8, month=5),
        of=5,
        hired=_HIRED,
        opening=april.closing_state,
    )
    june = month(
        ccnl,
        "4",
        absent(8, 19, 80, month=6),
        of=6,
        hired=_HIRED,
        opening=may.closing_state,
    )

    assert [accrued(r)["rol"] for r in (april, may, june)] == [
        Decimal("6.0000"),
        Decimal("12.0000"),
        Decimal("12.0000"),
    ]
    assert accrued(june)["ferie"] == Decimal("6.5000")


@pytest.mark.parametrize("ccnl", _FILES)
def test_a_month_without_pay_leaves_no_hours_to_pay(ccnl: str) -> None:
    """62.26 and 27.67 on 30 April, a strike included; none after the month."""
    end = date(2026, 4, 30)
    whole, strike, off = (
        paid(month(ccnl, "4", *events, hired=_HIRED, ended=end))
        for events in ((), (STRIKE,), (MONTH,))
    )

    assert whole == strike
    assert (whole["rol"], whole["ex_festivita"]) == (Decimal("62.26"), Decimal("27.67"))
    assert set(off) == {"ferie"}
