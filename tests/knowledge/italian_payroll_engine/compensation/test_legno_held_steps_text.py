"""Legno arredamento, art. 40 (renewal of 2026, PDF pp. 35-36): steps before 2027.

"Gli aumenti periodici maturati fino alla data del 31/12/2026 verranno aggiornati
ai nuovi valori allo scadere del 6° biennio di anzianità di servizio presso
l'azienda; per i lavoratori che abbiano già maturato tale anzianità gli aumenti
periodici verranno aggiornati a decorrere dal 1/01/2027".  A step is paid "dal
primo mese immediatamente successivo" to the one it matures in.

Table: AS1 9.09 then 10.91; AD3 14.77 then 17.72.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.legno_cases import month

pytestmark = pytest.mark.census("legno-arredamento-federlegno")
_OPERAIO, _QUADRO = WorkerCategory.OPERAIO, WorkerCategory.QUADRO


@pytest.mark.parametrize(
    ("level", "category", "hired", "when", "amount"),
    [
        pytest.param(
            "AS1", _OPERAIO, date(2020, 3, 1), (2027, 1), "27.27", id="three-steps"
        ),
        pytest.param(
            "AS1", _OPERAIO, date(2022, 12, 10), (2027, 1), "18.18", id="december"
        ),
        pytest.param(
            "AS1", _OPERAIO, date(2023, 1, 10), (2027, 2), "20.00", id="january"
        ),
        pytest.param(
            "AD3", _QUADRO, date(2015, 2, 10), (2027, 2), "73.85", id="month-before-12"
        ),
        pytest.param(
            "AD3", _QUADRO, date(2015, 2, 10), (2027, 3), "88.60", id="twelve-years"
        ),
        pytest.param(
            "AD3", _QUADRO, date(2010, 2, 10), (2027, 1), "88.60", id="long-before"
        ),
        pytest.param(
            "AD3", _QUADRO, date(2010, 2, 10), (2026, 12), "73.85", id="december-2026"
        ),
    ],
)
def test_the_steps_of_before_2027(
    level: str,
    category: WorkerCategory,
    hired: date,
    when: tuple[int, int],
    amount: str,
) -> None:
    """Three steps 3 x 9.09 = 27.27, not 32.73.

    Two steps, the second matured on 10 December 2026: 18.18; on 10 January 2027:
    9.09 + 10.91 = 20.00.  Five steps of AD3: 73.85, and 88.60 once the twelve
    years of 10 February 2027 are over.
    """
    result = month(level, when, hired=hired, category=category)
    paid = [i.amount for i in result.pay_items if i.item_id.startswith("seniority_")]

    assert paid == [Decimal(amount)]
