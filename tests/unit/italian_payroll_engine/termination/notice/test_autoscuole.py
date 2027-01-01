"""Autoscuole art. 32: level 1 holds operai and impiegati.

"a) mesi 4 (quattro) per i quadri intermedi; b) mesi 2 (due) per tutti gli
altri lavoratori. [...] Nel caso di dimissioni da parte dell'impiegato i
termini di preavviso sono ridotti alla metà."  Level 1 (fattorino, addetto
alle pulizie, usciere) holds both categories, so its resignation needs the
worker's category; its dismissal does not.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_HIRED = date(2025, 1, 1)


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("level", "cause", "category", "months"),
    [
        ("Q", _D, WorkerCategory.QUADRO, 4),
        ("Q", _R, WorkerCategory.QUADRO, 2),
        ("3", _D, WorkerCategory.IMPIEGATO, 2),
        ("3", _R, WorkerCategory.IMPIEGATO, 1),
        ("1", _D, None, 2),
        ("1", _R, WorkerCategory.IMPIEGATO, 1),
        ("1", _R, WorkerCategory.OPERAIO, 2),
    ],
)
def test_the_months_of_art_32(
    level: str,
    cause: TerminationCause,
    category: WorkerCategory | None,
    months: int,
) -> None:
    """Halved on the resignation of an impiegato or a quadro."""
    work = load_ccnl("autoscuole-unasca").work_rules
    assert work is not None
    assert work.notice is not None

    band = work.notice.band(level, cause, 14, category, _HIRED)

    assert band is not None
    assert (band.months, band.days) == (months, 0)
