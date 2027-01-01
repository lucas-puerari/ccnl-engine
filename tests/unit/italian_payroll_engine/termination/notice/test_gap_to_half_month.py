"""ANIEM art. 71: the days up to the middle or the end of the month add up.

"I termini di cui sopra decorrono dalla metà o dalla fine di ciascun mese,
considerandosi come maggior termine di preavviso i giorni eventualmente
intercorrenti tra la effettiva comunicazione e la metà o la fine del mese."
"""

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.rules import notice_period
from italian_payroll_engine.termination.notice.types import NoticeStart

_GAP = NoticeStart.FIRST_OR_SIXTEENTH_WITH_GAP
_BAND = NoticeBand(levels=("6",), causes=(TerminationCause.DISMISSAL,), months=2)


@pytest.mark.parametrize(
    ("received", "first", "last", "added"),
    [
        (date(2026, 3, 10), date(2026, 3, 11), date(2026, 5, 15), 5),
        (date(2026, 3, 15), date(2026, 3, 16), date(2026, 5, 15), 0),
        (date(2026, 3, 31), date(2026, 4, 1), date(2026, 5, 31), 0),
        (date(2026, 3, 20), date(2026, 3, 21), date(2026, 5, 31), 11),
    ],
)
def test_the_notice_runs_from_the_day_after_to_the_band_from_the_half_month(
    received: date, first: date, last: date, added: int
) -> None:
    """2 months on an act of 10 March: 11 March to 15 May, 5 days added."""
    period = notice_period(_BAND, received, _GAP)

    assert (period.first_day, period.last_day, period.added_days) == (
        first,
        last,
        added,
    )


def test_level_4_needs_the_category() -> None:
    """Level 4 holds operai (7 days) and impiegati (1 1/2 months)."""
    work = load_ccnl("edilizia-pmi-confapi-aniem").work_rules
    assert work is not None
    assert work.notice is not None
    hired = date(2025, 1, 1)
    operaio = work.notice.band(
        "4", TerminationCause.DISMISSAL, 14, WorkerCategory.OPERAIO, hired
    )
    impiegato = work.notice.band(
        "4", TerminationCause.RESIGNATION, 14, WorkerCategory.IMPIEGATO, hired
    )

    assert operaio is not None
    assert (operaio.days, operaio.starts) == (7, NoticeStart.DAY_AFTER)
    assert impiegato is not None
    assert (impiegato.months, impiegato.days) == (0, 22)
