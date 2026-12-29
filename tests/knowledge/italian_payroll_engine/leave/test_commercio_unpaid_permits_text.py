"""Commercio art. 161, the permits in a period without pay (2026 text, p. 187).

Page image: "al lavoratore verrà corrisposto un dodicesimo dei permessi di cui
al presente articolo per ogni mese intero di servizio prestato, non computandosi,
a tal fine, i periodi in cui non è dovuta, a carico del datore di lavoro,
retribuzione secondo norma di legge e di contratto."  Art. 208 (p. 222) counts a
fraction of fifteen days or more as the month; art. 202 (p. 218) keeps the
permits in the parental leave.

72 / 12 = 6 hours of ROL and 32 / 12 = 2.6667 of ex festività, both of art. 161.
April 2026: the month without pay none, the 15th and the days before off leave
fifteen days and the month; off to the 16th, fourteen, none.  Art. 6 of the
protocol of the operatori di vendita (p. 495, level OV1) has the same words.

Level 4, hired in 2020, 1,823.00 over 168 on 30 April: 65.11 and 28.94.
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

pytestmark = pytest.mark.census("commercio-confcommercio")

_ID = "commercio-confcommercio"
_HIRED = date(2020, 1, 1)


@pytest.mark.parametrize("level", ["4", "OV1"])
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
    level: str, event: WorkEvent, months: int
) -> None:
    """Fifteen days with pay keep the twelfth; the ferie do not move."""
    result = month(_ID, level, event, hired=_HIRED)

    assert accrued(result) == {
        "ferie": Decimal("2.1667"),
        "rol": months * Decimal("6.0000"),
        "ex_festivita": months * Decimal("2.6667"),
    }


def test_a_month_without_pay_leaves_no_hours_to_pay() -> None:
    """65.11 and 28.94 on 30 April, a strike included; none after the month."""
    end = date(2026, 4, 30)
    whole, strike, off = (
        paid(month(_ID, "4", *events, hired=_HIRED, ended=end))
        for events in ((), (STRIKE,), (MONTH,))
    )

    assert whole == strike
    assert (whole["rol"], whole["ex_festivita"]) == (Decimal("65.11"), Decimal("28.94"))
    assert set(off) == {"ferie"}
