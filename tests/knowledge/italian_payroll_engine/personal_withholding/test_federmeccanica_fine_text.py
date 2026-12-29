"""Federmeccanica 22 November 2025: the most of a fine.

Sez. Quarta Titolo VII art. 8 c (p. 188): "multa non superiore a tre ore di
retribuzione oraria calcolata sul minimo tabellare".  C3 in June 2026:
2,211.43 / 173 = 12.7828, three hours 38.35, with or without a scatto.  The
four hours of the law are of the whole hour: 2,241.07 / 173 x 4 = 51.82 with a
scatto, 51.13 without.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import DisciplinaryFineEvent
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_DAY = date(2026, 6, 10)


@pytest.mark.parametrize(
    ("hired", "legal"),
    [
        pytest.param(date(2024, 1, 1), "51.82", id="one-scatto"),
        pytest.param(date(2026, 1, 1), "51.13", id="no-scatto"),
    ],
)
def test_a_fine_is_withheld_up_to_three_hours_of_the_minimo(
    hired: date, legal: str
) -> None:
    """The scatto raises the cap of the law, not the one of the CCNL."""
    fined = run(6, DisciplinaryFineEvent(_DAY, Decimal(100)), hired=hired)
    (decision,) = (d for d in fined.decisions if d.capability == "disciplinary_fine")

    assert decision.amount == Decimal("38.35")
    assert decision.inputs["cap"] == Decimal(legal)
    assert run(6, hired=hired).period_net - fined.period_net == Decimal("38.35")
    (issue,) = (i for i in fined.issues if i.code == "disciplinary_fine_above_cap")
    assert "exceeds 3 hours of the minimo, 38.35 (CCNL)" in issue.message


def test_a_fine_within_the_cap_is_whole() -> None:
    """Thirty euro are withheld as stated."""
    fined = run(6, DisciplinaryFineEvent(_DAY, Decimal(30)))
    assert run(6).period_net - fined.period_net == Decimal(30)
