"""Federmeccanica 22 November 2025, Title II art. 1 point 1.2 (p. 68).

"I lavoratori inquadrati nel Livello D1 dopo 18 mesi di ininterrotta
permanenza passeranno al Livello D2" (impiegati, B c); for an operaio "il
passaggio al livello D2 avverrà comunque entro il termine di 36 mesi" (A c);
an impiegato hired at C2 with the diploma passes "in ogni caso al Livello C3
dopo 24 mesi" (B b).  For one kept in service after an apprenticeship "il
periodo di apprendistato sarà considerato utile in misura pari a 12 mesi" (annex,
art. 13, p. 227): the words of the notice say it.

Minimi from 1 June 2026: D1 1,784.94, D2 1,979.37, C2 2,064.88, C3 2,211.43.
1,979.37 - 1,784.94 = 194.43 and 2,211.43 - 2,064.88 = 146.55 a month.

September 2026: hired on 31 March 2025, 18 months end on 30 September 2026;
on 30 September 2023, 36 months end on that day; on 30 September 2024, 24.
Hired a day later, they end in October.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.employment.fact.passage.rules import LEVEL_PASSAGE_REACHED
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    run,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.inputs import WorkerCategory

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")


def _notices(result: PeriodResult) -> list[str]:
    return [i.message for i in result.issues if i.code == LEVEL_PASSAGE_REACHED]


@pytest.mark.parametrize(
    ("level", "category", "hired", "words"),
    [
        pytest.param(
            "D1",
            IMPIEGATO,
            date(2025, 3, 31),
            ("from level D1 to level D2 after 18 months", "194.43"),
            id="impiegato-D1",
        ),
        pytest.param(
            "D1",
            OPERAIO,
            date(2023, 9, 30),
            ("from level D1 to level D2 after 36 months", "194.43"),
            id="operaio-D1",
        ),
        pytest.param(
            "C2",
            IMPIEGATO,
            date(2024, 9, 30),
            (
                "from level C2 to level C3 after 24 months",
                "diploma",
                "the training counts for 12 of them",
                "146.55",
            ),
            id="impiegato-C2",
        ),
    ],
)
def test_the_passages(
    level: str, category: WorkerCategory, hired: date, words: tuple[str, ...]
) -> None:
    """The notice from the month the months end in, the pay of the level kept."""
    reached = run(9, level=level, category=category, hired=hired)
    (notice,) = _notices(reached)
    later = run(9, level=level, category=category, hired=hired + timedelta(days=1))

    assert all(word in notice for word in words)
    assert "2026-09-30" in notice
    assert not _notices(later)
    assert reached.period_gross == later.period_gross


@pytest.mark.parametrize(
    ("level", "category"), [("C2", OPERAIO), ("D2", OPERAIO), ("C3", IMPIEGATO)]
)
def test_the_levels_without_a_passage(level: str, category: WorkerCategory) -> None:
    """The article moves by the months a D1 and an impiegato at C2 alone."""
    assert not _notices(run(9, level=level, category=category, hired=date(2010, 1, 1)))
