"""Chimica and Tessile: the maternity top-up lasts five months of the calendar.

Chimica, renewal of 15 April 2025, art. 32 (PDF p. 38): "fino a raggiungere il
100% della normale retribuzione globale di fatto per i primi cinque mesi di
assenza".  Tessile, CCNL of 31 January 2022, art. 95 (PDF p. 99): "fino al 100%
della retribuzione netta normale mensile per i primi 5 mesi".

A leave from 1 July to 10 December 2026: the five months end on 30 November,
the 150th day would be 27 November.  All of November is topped up:

- Chimica D1: 2,451.26 a month; INPS 2,451.26 x 13 / 12 x 80% = 2,124.43;
  2,451.26 - 2,124.43 = 326.83 (294.15 for 27 days).
- Tessile level 4: 1,938.95 a month; INPS 1,680.42, of which 129.26 for the
  thirteenth, left out by the nota a verbale n. 1; 1,551.16 over 1 less the 9.49%
  of the worker 1,713.80; 1,938.95 - 1,713.80 = 225.15 (202.64 for 27 days).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import MaternityLeaveEvent
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_LEAVE = MaternityLeaveEvent(date(2026, 7, 1), date(2026, 12, 10))


def _lines(ccnl_id: str, level: str, month: int) -> dict[str, Decimal]:
    result = run(
        "regular",
        month,
        ccnl=ccnl_id,
        events=(_LEAVE,),
        employment={"level_code": level},
    )
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt" in i.item_id
    }


@pytest.mark.parametrize(
    ("ccnl_id", "level", "inps", "top_up"),
    [
        ("chimica-farmaceutica-federchimica", "D1", "2124.43", "326.83"),
        ("tessile-smi", "4", "1680.42", "225.15"),
    ],
    ids=["chimica-farmaceutica-federchimica", "tessile-smi"],
)
def test_the_fifth_month_is_topped_up_whole(
    ccnl_id: str, level: str, inps: str, top_up: str
) -> None:
    """November to its last day; December has the INPS indemnity alone."""
    november = _lines(ccnl_id, level, 11)
    assert (november["inps"], november["intg"]) == (Decimal(inps), Decimal(top_up))
    assert set(_lines(ccnl_id, level, 12)) == {"abs", "inps"}
