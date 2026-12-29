"""Studi art. 91 c. 6, the permits in a period without pay (2024 text, p. 47).

Page image: "al lavoratore verrà corrisposto un dodicesimo dei permessi di cui al
presente articolo per ogni mese intero di servizio prestato, non computandosi a
tal fine, i periodi in cui non è dovuta, a carico del datore di lavoro,
retribuzione secondo norma di legge e di contratto."  Art. 130 (p. 68) counts a
fraction of fifteen days or more as the month; the parental leave counts for
"ferie, permessi" (p. 59).

40 / 12 = 3.3333 hours of ROL.  The 32 hours of art. 98 (p. 51), 2.6667 a month,
are of another article, which has no such words.

Level 4, hired in 2018, 1,635.42 over 170 on 30 April: 32.07.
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

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")

_ID = "studi-professionali-confprofessioni"
_HIRED = date(2018, 1, 1)


@pytest.mark.parametrize(
    ("event", "months"),
    [
        (MONTH, 0),
        (absent(1, 16, 88), 0),
        (HALF, 1),
        (WEEK, 1),
        (STRIKE, 1),
        (HOUR, 1),
        (PARENTAL, 1),
    ],
    ids=["month", "to-the-16th", "half", "week", "strike", "hour", "parental"],
)
def test_the_days_without_pay_do_not_make_the_month(
    event: WorkEvent, months: int
) -> None:
    """Fifteen days with pay keep the twelfth of art. 91; art. 98 does not move."""
    result = month(_ID, "4", event, hired=_HIRED)

    assert accrued(result) == {
        "ferie": Decimal("1.8333"),
        "rol": months * Decimal("3.3333"),
        "ex_festivita": Decimal("2.6667"),
    }


def test_a_month_without_pay_leaves_no_hours_of_article_91_to_pay() -> None:
    """32.07 on 30 April, a strike included; none after the month."""
    end = date(2026, 4, 30)
    whole, strike, off = (
        paid(month(_ID, "4", *events, hired=_HIRED, ended=end))
        for events in ((), (STRIKE,), (MONTH,))
    )

    assert whole == strike
    assert whole["rol"] == Decimal("32.07")
    assert set(off) == {"ferie", "ex_festivita"}
