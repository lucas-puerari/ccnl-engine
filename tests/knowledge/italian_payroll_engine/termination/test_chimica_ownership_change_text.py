"""Chimica-farmaceutica art. 21 point 2 (text of 19 July 2018, PDF p. 76).

"Ai quadri si riconosce, in caso di trasferimento di proprietà dell'impresa, un
trattamento - aggiuntivo al TFR - pari ad un terzo dell'indennità sostitutiva del
preavviso spettante in caso di licenziamento, sempre che, entro 90 giorni dalla data
legale dell'avvenuto cambiamento, proceda alla risoluzione del rapporto di lavoro
senza effettuazione del preavviso."

Hired on 1 January 2015, September 2026.  A1: 3,338.48 and 190.00 of EAR, 3,528.48;
with the rateo of the 13th 3,822.52; four months past ten years, a third is
5,096.69.  Q1 of the Lubrificanti e GPL: 3,652.00 and 180.00, 3,832.00; with the
13th and the 14th 4,470.6667; six months past ten years, a third is 8,941.33.

DECLARED READING: out of the INPS base (art. 12 c. 4 b L. 153/1969).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.chimica_cases import CCNL
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_HIRED = date(2015, 1, 1)
_ACT = date(2026, 9, 10)
_LAST = date(2026, 6, 12)
_KIND = "ownership_change_indemnity_item"
_QUADRO = WorkerCategory.QUADRO
_LEFT, _FIRED = TerminationCause.RESIGNATION, TerminationCause.DISMISSAL


def _run(
    level: str,
    sector: str,
    changed: date | None,
    category: WorkerCategory = _QUADRO,
    cause: TerminationCause = _LEFT,
) -> PeriodResult:
    just_cause = False if cause is _LEFT else None
    return run(
        "regular",
        9,
        ccnl=CCNL,
        hired=_HIRED,
        period=EmploymentPeriod(_HIRED, _ACT, ended_by=cause, just_cause=just_cause),
        events=(NoticeIndemnityEvent(_ACT, ownership_changed_on=changed),),
        employment={"level_code": level, "category": category, "roles": frozenset()},
        employer={"subsector": sector, "second_level_premium": True},
    )


@pytest.mark.parametrize(
    ("level", "sector", "amount"),
    [("A1", "chimica", "5096.69"), ("Q1", "lubrificanti", "8941.33")],
    ids=["chimica", "lubrificanti"],
)
def test_a_third_of_the_notice(level: str, sector: str, amount: str) -> None:
    """Ninety days after the change, and nothing owed for the notice."""
    result = _run(level, sector, _LAST)
    (item,) = [i for i in result.pay_items if i.kind == _KIND]

    assert item.amount == Decimal(amount)
    assert not [i for i in result.issues if i.code == "notice_owed_by_worker"]


@pytest.mark.parametrize(
    ("changed", "level", "category", "cause"),
    [
        (date(2026, 6, 11), "A1", _QUADRO, _LEFT),
        (None, "A1", _QUADRO, _LEFT),
        (_LAST, "A1", _QUADRO, _FIRED),
        (_LAST, "D1", WorkerCategory.IMPIEGATO, _LEFT),
    ],
    ids=["91-days", "no-change", "dismissed", "impiegato"],
)
def test_who_has_the_ordinary_notice(
    changed: date | None,
    level: str,
    category: WorkerCategory,
    cause: TerminationCause,
) -> None:
    """Past the days, without a change, on a dismissal, for another category."""
    result = _run(level, "chimica", changed, category, cause)

    assert not [i for i in result.pay_items if i.kind == _KIND]
