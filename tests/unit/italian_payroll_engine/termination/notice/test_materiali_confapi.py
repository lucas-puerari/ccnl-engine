"""Materiali Confapi, Disciplina Lapidei, art. 69: operai, intermedi, impiegati.

"Il lavoratore dimissionario è tenuto a dare un preavviso di dimissioni
secondo termini ridotti al 50%" (intermedi).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.types import NoticeStart

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_INTER = frozenset({"intermedio"})


@pytest.mark.census("materiali-costruzione-lapidei-confapi")
@pytest.mark.parametrize(
    ("level", "category", "roles", "cause", "months", "expected"),
    [
        ("5", _O, frozenset(), _D, 130, (0, 7, NoticeStart.DAY_AFTER)),
        ("3", _O, _INTER, _D, 80, (1, 15, NoticeStart.FIRST_OR_SIXTEENTH)),
        ("3", _O, _INTER, _R, 80, (0, 22, NoticeStart.FIRST_OR_SIXTEENTH)),
        ("5", _O, _INTER, _R, 30, (0, 7, NoticeStart.FIRST_OR_SIXTEENTH)),
        ("6", _I, frozenset(), _R, 30, (0, 20, NoticeStart.DAY_AFTER)),
        (
            "2",
            WorkerCategory.QUADRO,
            frozenset(),
            _D,
            130,
            (4, 0, NoticeStart.DAY_AFTER),
        ),
    ],
)
def test_the_band_by_category_role_and_cause(
    level: str,
    category: WorkerCategory,
    roles: frozenset[str],
    cause: TerminationCause,
    months: int,
    expected: tuple[int, int, NoticeStart],
) -> None:
    """Operai a week; intermedi halved on resignation; impiegati in full."""
    work = load_ccnl("materiali-costruzione-lapidei-confapi").work_rules
    assert work is not None
    notice = work.notice
    assert notice is not None
    band = notice.band(level, cause, months, category, date(2015, 1, 1), roles=roles)

    assert band is not None
    starts = notice.start_of(band, date(2026, 3, 2))
    assert (band.months, band.days, starts) == expected
    assert band.indemnity_hours == (
        Decimal(40) if category is _O and not roles else None
    )
