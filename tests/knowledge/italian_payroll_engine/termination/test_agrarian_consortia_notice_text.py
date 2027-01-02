"""Consorzi agrari 2024-2027, art. 47: the notice of the consortium.

c. 2: "fino a cinque anni di servizio: due mesi; b) superati i cinque anni di
servizio: tre mesi"; c. 6: from the middle or the end of a month; c. 7: the
pay the worker would have had, with the elements of art. 2121 c.c., so with
the thirteenth and the fourteenth.

Level 3, dismissed on 31 March 2026: 1,574.42 + 530.19 of contingency =
2,104.61, x 14/12 x 2 = 4,910.76.  Hired in January 2019, with three biennial
steps of 45.19: 2,240.18 x 14/12 x 3 = 7,840.63.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("consorzi-agrari-assocap")


@pytest.mark.parametrize(
    ("hired", "last_day", "amount"),
    [
        (date(2025, 1, 1), "2026-05-31", "4910.76"),
        (date(2019, 1, 1), "2026-06-30", "7840.63"),
    ],
    ids=["up-to-five-years", "after-five-years"],
)
def test_the_notice_not_given(hired: date, last_day: str, amount: str) -> None:
    """Two or three months from 1 April."""
    result = run(
        "regular",
        3,
        ccnl="consorzi-agrari-assocap",
        hired=hired,
        ended=date(2026, 3, 31),
        employment={"level_code": "3"},
        events=(NoticeIndemnityEvent(date(2026, 3, 31)),),
    )
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["notice_last_day"] == last_day
    assert [
        i.amount for i in result.pay_items if i.kind == "notice_indemnity_item"
    ] == [Decimal(amount)]
