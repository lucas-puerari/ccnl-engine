"""Autostrade e trafori, art. 45 (p. 71): the notice not given.

c. 1 lett. c 2): "per i lavoratori che hanno superato il decimo anno di
anzianità ... mesi 2 e giorni 15 per il personale di livello B1, B"; c. 3:
from the 1st or the 16th; c. 4: an indemnity equal to the pay of the notice
not given; the ratei of the 13th and 14th are in it by art. 2121 c.c.

Level B in March 2026, hired in January 2015 (five biennial steps of 30.68):
2,388.35 + 153.40 + 529.40 + 81.34 + 31.25 = 3,183.74 for 14 months and the
EDR of 10.33 for 13.  A month with the ratei is 3,183.74 x 14/12 + 10.33 x
13/12 = 3,725.554; two and a half months are 9,313.89.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("autostrade-trafori")


def test_dismissal_of_a_b_level_over_ten_years() -> None:
    """Dismissed on 31 March 2026: from 1 April to 15 June."""
    result = run(
        "regular",
        3,
        ccnl="autostrade-trafori",
        hired=date(2015, 1, 1),
        ended=date(2026, 3, 31),
        employment={"level_code": "B", "category": WorkerCategory.IMPIEGATO},
        events=(NoticeIndemnityEvent(date(2026, 3, 31)),),
    )
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["notice_last_day"] == "2026-06-15"
    assert [
        i.amount for i in result.pay_items if i.kind == "notice_indemnity_item"
    ] == [Decimal("9313.89")]
