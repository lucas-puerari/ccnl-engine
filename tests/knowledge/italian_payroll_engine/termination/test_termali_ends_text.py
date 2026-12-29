"""Terme Federterme arts. 14 and 42: the end of the employment.

CCNL of 8 October 2024: art. 42 II (PDF p. 50) sets the indemnity at the
"normale retribuzione per il periodo di mancato preavviso", 1/12 of the
thirteenth and of the fourteenth added (art. 2121 c.c.); IX starts the notice
"dalla metà o dalla fine di ciascun mese", so the act of 10 March opens it on
the 16th.  Art. 14 III and IV (pp. 23-24): in probation no notice, and at its
end the days worked, the ratei, the TFR and the ferie.

By hand, March 2026, the fourteenth without the EDR of 10.32:

- level 5 of 2025, 1,464.11 + 122.01 + 121.15 = 1,707.27 x 20 / 30 = 1,138.18;
- level 5 of 2018 with four increments, 1,509.55 + 125.80 + 124.94 = 1,760.28;
- level 3 of 2018, 1,730.46 + 144.21 + 143.35 = 2,018.01 x 1.5 = 3,027.02;
- level 6 of 2025, 1,346.49 + 112.21 + 111.35 = 1,570.04 x 15 / 30 = 785.02.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
    tfr_quota,
)

pytestmark = pytest.mark.census("aziende-termali-federterme")

_ID = "aziende-termali-federterme"
_IMPIEGATO, _OPERAIO = WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO
_ACT = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("level", "hired", "category", "amount", "last"),
    [
        ("5", date(2025, 1, 1), _IMPIEGATO, "1138.18", "2026-04-04"),
        ("5", date(2018, 3, 1), _IMPIEGATO, "1760.28", "2026-04-15"),
        ("3", date(2018, 3, 1), _IMPIEGATO, "3027.02", "2026-04-30"),
        ("6", date(2025, 1, 1), _OPERAIO, "785.02", "2026-03-30"),
    ],
    ids=["twenty-days", "a-month", "a-month-and-a-half", "fifteen-days"],
)
def test_the_indemnity_of_the_notice(
    level: str, hired: date, category: WorkerCategory, amount: str, last: str
) -> None:
    """Paid on a dismissal, withheld on a resignation (III)."""
    leaver = Leaver(_ID, level, hired, category)
    owed = decision(terminate(leaver, _ACT), "notice_indemnity_due")
    withheld = decision(
        terminate(leaver, _ACT, TerminationCause.RESIGNATION),
        "notice_withheld_from_worker",
    )

    assert (owed.amount, owed.inputs["notice_last_day"]) == (Decimal(amount), last)
    assert withheld.amount == Decimal(amount)


@pytest.mark.parametrize(
    "cause",
    [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION],
    ids=["dismissal", "resignation"],
)
def test_the_end_in_probation(cause: TerminationCause) -> None:
    """2 to 18 March, level 5: no notice, the ratei, the ferie and the TFR.

    18 / 30 of the month 878.48, ratei 122.01 and 121.15, a twelfth of the
    ferie 13.33 hours x 8.446951 = 112.63.  The ferie and the EDR of the
    month, 6.19, are out of the TFR (art. 43 II): 1,115.45 / 13.5 = 82.63 less
    the 0.50% of L. 297/1982 on 1,234.27, 6.17.
    """
    result = terminate(
        Leaver(_ID, "5", date(2026, 3, 2), _IMPIEGATO),
        date(2026, 3, 18),
        cause,
        probation_until=date(2026, 3, 25),
    )
    paid = {
        kind: [i.amount for i in result.pay_items if i.kind == kind]
        for kind in ("extra_month_earning", "leave_settlement_item")
    }

    assert decision(result, "notice_not_owed_in_probation").amount == 0
    assert paid == {
        "extra_month_earning": [Decimal("122.01"), Decimal("121.15")],
        "leave_settlement_item": [Decimal("112.63")],
    }
    assert result.period_gross == Decimal("1234.27")
    assert tfr_quota(result) == Decimal("76.46")
