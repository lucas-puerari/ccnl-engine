"""Industria turistica: fines, union dues, board and training of apprentices.

CCNL of 14 November 2016 (PDF pages).  Level C2 in September 2026: 1,706.59 a
month, 65.6381 a day over 26, 9.922035 an hour over 172.

- Art. 95, p. 111: "multa non superiore all'importo di tre ore di lavoro":
  29.77.  Art. 96, p. 113: an absence "fino a tre giorni" 5% "della retribuzione
  non corrisposta", up to five days 10%: 3.28, 9.85, 26.26, and at five days
  32.82, stopped by the three hours.
- Art. 35, p. 66: the dues "non sarà inferiore all'1% della paga base e
  contingenza in atto al 1° gennaio di ciascun anno e per quattordici
  mensilità": 1% of 1,671.59, 16.72, on the 14th too.
- Allegato 7, p. 313: a meal 0,90, a breakfast 0,16, a night 1,00 from
  1 November 2016: twenty meals, ten breakfasts and five nights 24.60.
- Art. 42, p. 76: the training out of the shift "con la retribuzione
  ordinaria": an apprentice one level below C2, 1,601.00 / 172 x 6 = 55.85.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import (
    BoardTakenEvent,
    DisciplinaryFineEvent,
    TrainingHoursEvent,
)
from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.federturismo_cases import items, run

pytestmark = pytest.mark.census("industria-turistica-federturismo")

_DAY = date(2026, 9, 15)
_FINE = "disciplinary_fine"


@pytest.mark.parametrize(
    ("absence", "days", "cap"),
    [
        (False, None, "29.77"),
        (True, 1, "3.28"),
        (True, 3, "9.85"),
        (True, 4, "26.26"),
        (True, 5, "29.77"),
        (True, 6, "29.77"),
    ],
)
def test_the_cap_of_a_fine(absence: bool, days: int | None, cap: str) -> None:
    """A fine of forty euro."""
    fine = DisciplinaryFineEvent(_DAY, Decimal(40), absence, days)
    result = run(9, events=(fine,))
    (paid,) = (d.amount for d in result.decisions if d.capability == _FINE)
    assert paid == Decimal(cap)


@pytest.mark.parametrize(
    ("month", "payroll"), [(9, None), (6, PayrollRun.fourteenth(2026, 6))]
)
def test_the_union_dues_of_the_pay_of_january(
    month: int, payroll: PayrollRun | None
) -> None:
    """The pay of January, not that of the month."""
    result = run(
        month, employment={"union_dues_from": date(2026, 1, 1)}, payroll=payroll
    )
    dues = [
        e.amount
        for e in result.ledger_entries
        if e.source_item_id.startswith("union_dues_")
    ]
    assert dues == [Decimal("16.72")]


def test_the_price_of_the_board_of_the_hotels() -> None:
    """Withheld from the net alone."""
    board = BoardTakenEvent(_DAY, meals=20, breakfasts=10, overnights=5)
    result = run(9, events=(board,))
    plain = run(9)
    assert plain.period_net - result.period_net == Decimal("24.60")
    assert plain.period_gross == result.period_gross


def test_the_training_out_of_the_shift_is_paid_plain() -> None:
    """Six hours at the pay of the level of classification."""
    apprentice = Apprentice(
        months_elapsed=8,
        track="professionalizzante_1_sotto",
        hired_on_unemployment_benefit=False,
    )
    result = run(
        9,
        events=(TrainingHoursEvent(_DAY, Decimal(6)),),
        employment={"contract_type": apprentice},
    )
    assert list(items(result, "_training").values()) == [Decimal("55.85")]
