"""Panificazione artigianato: art. 56 tables, art. 55 four weeks on closure.

Levels 1S to 6 are of the food crafts (FLAI print, PDF p. 106).
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.causes.types import DismissalGround
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.types import NoticeStart

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_CLOSURE = DismissalGround.CLOSURE


@pytest.mark.parametrize(
    ("level", "category", "cause", "ground", "expected"),
    [
        ("A1S", WorkerCategory.QUADRO, _R, None, (45, NoticeStart.FIRST_OR_SIXTEENTH)),
        ("A3", _I, _D, None, (30, NoticeStart.FIRST_OR_SIXTEENTH)),
        ("A3", _O, _D, _CLOSURE, (30, NoticeStart.DAY_AFTER)),
        ("B4", _O, _R, None, (15, NoticeStart.DAY_AFTER)),
        ("B4", _O, _D, _CLOSURE, (28, NoticeStart.DAY_AFTER)),
        ("B3S", _I, _D, _CLOSURE, (45, NoticeStart.FIRST_OR_SIXTEENTH)),
        ("1S", WorkerCategory.QUADRO, _R, None, (120, NoticeStart.FIRST_OR_SIXTEENTH)),
        ("3A", _O, _D, None, (45, NoticeStart.DAY_AFTER)),
        ("5", _O, _D, None, (15, NoticeStart.DAY_AFTER)),
        ("5", _O, _D, _CLOSURE, (28, NoticeStart.DAY_AFTER)),
        ("5", _I, _D, _CLOSURE, (30, NoticeStart.FIRST_OR_SIXTEENTH)),
    ],
)
def test_the_band_by_level_and_ground(
    level: str,
    category: WorkerCategory,
    cause: TerminationCause,
    ground: DismissalGround | None,
    expected: tuple[int, NoticeStart],
) -> None:
    """A closure takes the longer of four weeks and the ordinary term."""
    work = load_ccnl("panificazione-artigianato-confartigianato").work_rules
    assert work is not None
    notice = work.notice
    assert notice is not None
    band = notice.band(level, cause, 30, category, date(2020, 1, 1), ground)

    assert band is not None
    assert (band.days, notice.start_of(band, date(2026, 3, 2))) == expected
