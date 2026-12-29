"""Chimica affini PMI art. 49 (CCNL 17 December 2009, PDF p. 246), the quadri.

"Ai quadri si conviene di riconoscere, in caso di trasferimento di proprietà
dell'azienda, un trattamento - aggiuntivo al T.F.R. - pari ad un terzo
dell'indennità sostitutiva del preavviso spettante in caso di licenziamento, sempre
che, entro 90 giorni dalla data legale dell'avvenuto cambiamento, procedano alla
risoluzione del rapporto di lavoro senza effettuazione del preavviso."

A quadro of level H hired on 1 January 2024, September 2026: 3,168.51 of minimo, one
scatto of 23.24 and 160.00 of function allowance, 3,351.75; with the rateo of the
13th, 3,351.75 x 13 / 12 = 3,631.0625.  Four months (art. 62 D) are 14,524.25 and a
third is 4,841.42.  At a TFR rate of 23% the tax apart is 1,113.53.

DECLARED READINGS: out of the INPS base, where the other reading takes 9.49% from the
worker, 459.45; the whole third when some days of the notice were worked.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent, TerminationTFREvent
from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(_run, 9, ccnl="chimica-affini-pmi-unionchimica", hired=date(2024, 1, 1))
_ACT = date(2026, 9, 10)
_LAST = date(2026, 6, 12)
_KIND = "ownership_change_indemnity_item"
_RESIGNED = TerminationCause.RESIGNATION
_QUADRO = WorkerCategory.QUADRO


@pytest.mark.parametrize("worked_to", [_ACT, date(2026, 9, 30)])
def test_a_quadro_who_leaves_within_ninety_days(worked_to: date) -> None:
    """A third of four months, no contributions, the tax of the TFR; no debt."""
    month = run(
        NoticeIndemnityEvent(_ACT, ownership_changed_on=_LAST),
        TerminationTFREvent(worked_to, Decimal(0), Decimal("0.23")),
        level="H",
        category=_QUADRO,
        ended=worked_to,
        ended_by=_RESIGNED,
    )
    plain = run(level="H", category=_QUADRO, ended=worked_to, ended_by=_RESIGNED)
    (item,) = [i for i in month.pay_items if i.kind == _KIND]

    assert item.amount == Decimal("4841.42")
    assert month.period_gross - plain.period_gross == Decimal("4841.42")
    assert month.period_net - plain.period_net == Decimal("4841.42") - Decimal(
        "1113.53"
    )
    cost = month.period_employer_cost - plain.period_employer_cost
    assert cost == Decimal("4841.42")
    assert not [i for i in month.issues if i.code == "notice_owed_by_worker"]


@pytest.mark.parametrize(
    ("changed", "level", "category", "cause"),
    [
        (date(2026, 6, 11), "H", _QUADRO, _RESIGNED),
        (None, "H", _QUADRO, _RESIGNED),
        (_LAST, "G", WorkerCategory.IMPIEGATO, _RESIGNED),
        (_LAST, "H", _QUADRO, TerminationCause.DISMISSAL),
    ],
    ids=["91-days", "no-change", "impiegato", "dismissed"],
)
def test_who_has_the_ordinary_notice(
    changed: date | None,
    level: str,
    category: WorkerCategory,
    cause: TerminationCause,
) -> None:
    """Past the days, without a change, for another category, on a dismissal."""
    month = run(
        NoticeIndemnityEvent(_ACT, ownership_changed_on=changed),
        level=level,
        category=category,
        ended=_ACT,
        ended_by=cause,
    )

    assert not [i for i in month.pay_items if i.kind == _KIND]


def test_a_notice_worked_in_full_owes_nothing() -> None:
    """The act of 10 May, four months to 10 September."""
    month = run(
        NoticeIndemnityEvent(date(2026, 5, 10), ownership_changed_on=date(2026, 5, 1)),
        level="H",
        category=_QUADRO,
        ended=_ACT,
        ended_by=_RESIGNED,
    )

    assert not [i for i in month.pay_items if i.kind == _KIND]
