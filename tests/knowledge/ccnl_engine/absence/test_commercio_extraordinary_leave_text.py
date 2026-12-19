"""Commercio: the paid congedi and the unpaid aspettative (2026 text).

Paid, the month keeps its pay and the caller states no absence: art. 169
"congedi retribuiti con facoltà di dedurli dai permessi individuali di cui
all'art. 161" (taken from the ROL, a ``LeaveTakenEvent``) and the "altri 5
giorni retribuiti" for exams; art. 170 c. 2, the days at the polling
stations "sono considerati, a tutti gli effetti, giorni di attività
lavorativa"; art. 171, "tre giorni complessivi di permesso retribuito
all'anno"; art. 173, the marriage leave of fifteen days "conservando il
diritto alla retribuzione di fatto"; art. 174, the 150 hours "permessi
retribuiti" in three years.

Unpaid, an ``AbsenceEvent`` with ``no_pay_due`` and ``suspends_accrual``:
art. 170 c. 3, the elected worker "in aspettativa non retribuita, per tutta
la durata del loro mandato"; art. 172, the leave for serious family reasons,
"non ha diritto alla retribuzione"; art. 176, the training leave, "non ha
diritto alla retribuzione"; art. 179, the leave of a drug-addicted worker
in rehabilitation; art. 205, "aspettativa non retribuita di 30 giorni" for
an international adoption.

Level 4, January 2026: 1,783.75 a month (base 1,257.46, contingenza 524.22,
third element 2.07); a day 1,783.75 / 26 = 68.61.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import AbsenceEvent, LeaveTakenEvent
from ccnl_engine.leave.types import LeaveBucket
from tests.knowledge.ccnl_engine.support import regular_period

pytestmark = pytest.mark.census("commercio-confcommercio")

_MONTH = Decimal("1783.75")


def _deductions(events: tuple[AbsenceEvent | LeaveTakenEvent, ...]) -> Decimal:
    result = regular_period(events=events)
    return -sum(
        (d.amount or Decimal(0) for d in result.decisions if d.capability == "absence"),
        Decimal(0),
    )


def test_a_paid_congedo_keeps_the_whole_month() -> None:
    """Artt. 169-174: no absence stated, nothing deducted, the month in full."""
    result = regular_period()
    assert result.period_gross == _MONTH
    assert not [i for i in result.pay_items if i.kind == "absence_deduction"]


def test_a_congedo_taken_from_the_permits_deducts_nothing() -> None:
    """Art. 169: the congedo deducted from the hours of art. 161."""
    event = LeaveTakenEvent(date(2026, 1, 12), LeaveBucket.ROL, Decimal(8))
    result = regular_period(events=(event,))
    assert result.period_gross == _MONTH
    assert _deductions((event,)) == 0


@pytest.mark.parametrize(
    "article", ["art-170-mandate", "art-172", "art-176", "art-179", "art-205"]
)
def test_an_unpaid_aspettativa_deducts_its_working_days(article: str) -> None:
    """Five working days from Monday 12 January: 5 x 68.61, the ratei suspended."""
    event = AbsenceEvent(
        date(2026, 1, 12),
        Decimal(40),
        end_date=date(2026, 1, 16),
        working_days=5,
        no_pay_due=True,
        suspends_accrual=True,
    )
    assert article
    assert _deductions((event,)) == Decimal("343.03")
