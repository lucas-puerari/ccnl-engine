"""Legno-arredamento arts. 82, 99 and 116 and Tabella 1.

"AE 2 = ex 2^ categoria: impiegati e operai", "AE 4 = ex 3^ categoria: solo
impiegati": the operaio of AE2 has 14 calendar days (art. 82), the
impiegato of AE2 one month up to 5 years (art. 116); the intermedio of AC2
one month and a half from 2 to 5 years (art. 99).
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.types import NoticeStart

_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


@pytest.mark.census("legno-arredamento-federlegno")
@pytest.mark.parametrize(
    ("level", "category", "service", "length"),
    [
        ("AE1", _O, 14, (0, 7)),
        ("AE2", _O, 14, (0, 14)),
        ("AE2", _I, 14, (1, 0)),
        ("AE2", _I, 61, (1, 15)),
        ("AE4", _I, 121, (2, 0)),
        ("AS2", _O, 14, (0, 21)),
        ("AS2", _I, 121, (2, 15)),
        ("AC2", None, 25, (1, 15)),
        ("AC1", None, 181, (2, 0)),
        ("AD1", None, 61, (3, 0)),
    ],
)
def test_the_notice_of_the_level_and_category(
    level: str,
    category: WorkerCategory | None,
    service: int,
    length: tuple[int, int],
) -> None:
    """Months and days of the band, the same on a resignation."""
    work = load_ccnl("legno-arredamento-federlegno").work_rules
    assert work is not None
    assert work.notice is not None

    for cause in (TerminationCause.DISMISSAL, TerminationCause.RESIGNATION):
        band = work.notice.band(level, cause, service, category, date(2020, 1, 1))
        assert band is not None
        assert (band.months, band.days) == length


def test_operai_start_any_day_and_impiegati_at_the_half_month() -> None:
    """Art. 82: "in qualunque giorno"; art. 116: "dalla metà o dalla fine"."""
    work = load_ccnl("legno-arredamento-federlegno").work_rules
    assert work is not None
    assert work.notice is not None
    notice = work.notice
    hired = date(2020, 1, 1)
    operaio = notice.band("AE2", TerminationCause.DISMISSAL, 14, _O, hired)
    impiegato = notice.band("AE2", TerminationCause.DISMISSAL, 14, _I, hired)
    assert operaio is not None
    assert impiegato is not None

    assert operaio.starts is NoticeStart.DAY_AFTER
    assert notice.starts is NoticeStart.FIRST_OR_SIXTEENTH
    assert impiegato.starts is None
