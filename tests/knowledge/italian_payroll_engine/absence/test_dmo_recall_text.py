"""DMO arts. 161 and 212: the recall to arms and the criminal proceedings.

Testo Unico of 29 September 2025.  Art. 161 c. 5 (PDF p. 50): in the recall "il
personale avrà diritto al trattamento previsto dalla Legge 10 giugno 1940, n. 653",
and c. 4 counts the period in the pay of the TFR.  INPS pays the impiegati of the
commerce directly, the employer advances the indemnity to the operai: the pay of the
days with 1/12 of each extra month.

Art. 212 (p. 61): the employer suspends a worker deprived of the personal liberty
"dal servizio e dallo stipendio o salario e ogni altro emolumento e compenso", and
the period "non sarà computato agli effetti dell'anzianità".

Level IV, 1,823.00 a month with two scatti.  Monday 2 to Friday 6 March are 1,823.00
x 5 / 26 = 350.58, and with two extra months 350.58 x 14 / 12 = 409.01. The TFR of
the month keeps the whole pay: 1,823.00 / 13.5 = 135.04, less the 0.50% of the INPS
base of 1,472, 7.36.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import AbsenceEvent, MilitaryRecallEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_CCNL = "dmo-federdistribuzione"


def _items(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


@pytest.mark.parametrize(
    ("category", "advanced"),
    [(WorkerCategory.IMPIEGATO, []), (WorkerCategory.OPERAIO, [Decimal("409.01")])],
    ids=["impiegato", "operaio"],
)
def test_the_recall_to_arms_of_art_161(
    category: WorkerCategory, advanced: list[Decimal]
) -> None:
    """The days deducted, the indemnity of the operaio advanced, the TFR whole."""
    recall = MilitaryRecallEvent(date(2026, 3, 2), date(2026, 3, 6))
    result = commercio_run(recall, ccnl_id=_CCNL, level_code="IV", category=category)

    (quota,) = result.closing_state.accrual.tfr_quotas
    assert _items(result, "absence_deduction") == [Decimal("350.58")]
    assert _items(result, "maternity_item") == advanced
    assert quota.amount == Decimal("127.68")


def test_the_suspension_of_art_212_pays_nothing() -> None:
    """The whole of March: no pay, no ferie."""
    arrest = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(176),
        end_date=date(2026, 3, 31),
        working_days=22,
        no_pay_due=True,
        suspends_accrual=True,
    )
    result = commercio_run(arrest, ccnl_id=_CCNL, level_code="IV")

    assert _items(result, "absence_deduction") == [Decimal("1823.00")]
    assert result.period_net == Decimal(0)
    assert [
        b.accrued for b in result.leave_balances if b.bucket is LeaveBucket.FERIE
    ] == [Decimal(0)]
