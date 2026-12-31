"""Comunicazione artigianato: art. 63 operai, art. 70 impiegati, 70 bis ICT."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.causes.types import DismissalGround
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.types import NoticeAbsence, NoticeStart

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.models import NoticeRules

_D = TerminationCause.DISMISSAL
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


def _rules(subsector: str | None) -> NoticeRules:
    work = load_ccnl("comunicazione-artigianato-confartigianato").work_rules
    assert work is not None
    notice = work.subsector_rules[subsector].notice if subsector else work.notice
    assert notice is not None
    return notice


@pytest.mark.census("comunicazione-artigianato-confartigianato")
@pytest.mark.parametrize(
    ("subsector", "level", "category", "ground", "expected"),
    [
        (None, "3", _O, None, (0, 40, NoticeStart.MONDAY)),
        (None, "6", _O, DismissalGround.CLOSURE, (0, 28, NoticeStart.DAY_AFTER)),
        (None, "3", _I, None, (2, 0, NoticeStart.FIRST_OR_FIFTEENTH)),
        (None, "1A", None, None, (3, 15, NoticeStart.FIRST_OR_FIFTEENTH)),
        ("ict", "3", _I, None, (3, 0, NoticeStart.FIRST_OR_FIFTEENTH)),
        ("ict", "1B", None, None, (5, 0, NoticeStart.FIRST_OR_FIFTEENTH)),
        ("ict", "4", _O, None, (0, 30, NoticeStart.MONDAY)),
    ],
)
def test_the_band_by_sector_level_and_category(
    subsector: str | None,
    level: str,
    category: WorkerCategory | None,
    ground: DismissalGround | None,
    expected: tuple[int, int, NoticeStart],
) -> None:
    """Seven years of service, a dismissal."""
    notice = _rules(subsector)
    band = notice.band(level, _D, 84, category, date(2019, 1, 1), ground)

    assert band is not None
    starts = notice.start_of(band, date(2026, 3, 2))
    assert (band.months, band.days, starts) == expected


def test_sickness_suspends_either_cause() -> None:
    """Art. 69: the sick worker is not in notice during the protection."""
    for subsector in (None, "ict"):
        rules = _rules(subsector)
        assert set(rules.suspended_by) == {NoticeAbsence.SICKNESS, NoticeAbsence.INJURY}
        assert set(rules.suspended_on) == {_D, TerminationCause.RESIGNATION}
