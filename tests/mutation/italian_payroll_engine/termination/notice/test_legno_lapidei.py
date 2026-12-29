"""Legno-lapidei artigianato: art. 91 and 99 of 2024, art. 86 of 2014."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.types import NoticeStart

_D = TerminationCause.DISMISSAL
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


@pytest.mark.parametrize(
    ("level", "category", "months", "expected"),
    [
        ("AS", WorkerCategory.QUADRO, 30, (2, 0, NoticeStart.DAY_AFTER)),
        ("AS", WorkerCategory.QUADRO, 130, (2, 15, NoticeStart.FIRST_OR_SIXTEENTH)),
        ("A", None, 30, (2, 0, NoticeStart.FIRST_OR_SIXTEENTH)),
        ("B", _O, 30, (2, 0, NoticeStart.DAY_AFTER)),
        ("B", _I, 130, (2, 15, NoticeStart.FIRST_OR_SIXTEENTH)),
        ("D", _O, 30, (1, 0, NoticeStart.DAY_AFTER)),
        ("D", _I, 80, (1, 15, NoticeStart.FIRST_OR_SIXTEENTH)),
        ("F", _O, 30, (0, 15, NoticeStart.DAY_AFTER)),
        ("1", None, 30, (2, 0, NoticeStart.FIRST_OR_SIXTEENTH)),
        ("5", _O, 30, (1, 0, NoticeStart.DAY_AFTER)),
        ("7", None, 30, (0, 15, NoticeStart.DAY_AFTER)),
    ],
)
def test_the_band_by_level_and_category(
    level: str,
    category: WorkerCategory | None,
    months: int,
    expected: tuple[int, int, NoticeStart],
) -> None:
    """Wood operai and stone by level; wood impiegati by service too."""
    work = load_ccnl("legno-lapidei-artigianato-confartigianato").work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(level, _D, months, category, date(2015, 1, 1))

    assert band is not None
    starts = work.notice.start_of(band, date(2026, 3, 2))
    assert (band.months, band.days, starts) == expected


def test_a_level_of_both_categories_needs_one() -> None:
    """Without the category, level D matches no band."""
    work = load_ccnl("legno-lapidei-artigianato-confartigianato").work_rules
    assert work is not None
    assert work.notice is not None

    assert work.notice.band("D", _D, 30, None, date(2015, 1, 1)) is None
