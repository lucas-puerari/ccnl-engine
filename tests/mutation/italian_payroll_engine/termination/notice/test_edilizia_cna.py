"""Edilizia artigianato CNA: art. 33 operai, art. 72 impiegati.

Art. 72: "In caso di dimissioni, i termini suddetti sono ridotti alla metà."
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.types import NoticeStart

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO

pytestmark = pytest.mark.census("edilizia-artigianato-cna")


@pytest.mark.parametrize(
    ("level", "category", "cause", "months", "expected"),
    [
        ("3", _O, _D, 30, (0, 7, True)),
        ("3", _O, _R, 40, (0, 10, True)),
        ("6", None, _D, 30, (2, 0, False)),
        ("7Q", WorkerCategory.QUADRO, _R, 130, (2, 0, False)),
        ("4", _I, _R, 30, (0, 22, False)),
        ("5", _I, _D, 80, (2, 0, False)),
        ("1", _I, _D, 130, (2, 0, False)),
        ("2", _I, _R, 80, (0, 22, False)),
    ],
)
def test_the_band_by_level_category_and_cause(
    level: str,
    category: WorkerCategory | None,
    cause: TerminationCause,
    months: int,
    expected: tuple[int, int, bool],
) -> None:
    """Operai in working days; impiegati by service, halved on resignation."""
    work = load_ccnl("edilizia-artigianato-cna").work_rules
    assert work is not None
    assert work.notice is not None
    band = work.notice.band(level, cause, months, category, date(2015, 1, 1))

    assert band is not None
    assert (band.months, band.days, band.working_days) == expected


def test_the_impiegati_start_at_the_half_month() -> None:
    """Operai from the next day, impiegati from the next 1st or 16th."""
    work = load_ccnl("edilizia-artigianato-cna").work_rules
    assert work is not None
    notice = work.notice
    assert notice is not None
    operaio = notice.band("3", _D, 30, _O, date(2015, 1, 1))
    impiegato = notice.band("3", _D, 30, _I, date(2015, 1, 1))
    assert operaio is not None
    assert impiegato is not None

    assert notice.start_of(operaio, date(2026, 3, 2)) is NoticeStart.DAY_AFTER
    assert (
        notice.start_of(impiegato, date(2026, 3, 2))
        is NoticeStart.FIRST_OR_SIXTEENTH_WITH_GAP
    )
