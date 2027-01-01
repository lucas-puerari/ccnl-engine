"""Energia e petrolio art. 50: a dismissal adds the days to the 15th or month end.

"se la data di decorrenza è diversa dal 15 o dal 30 (o 28 o 31) del mese, i
periodi [...] si considerano aumentati di un numero di giorni pari quelli
mancanti al 15 o al 30 (o 28 o 31) del mese."
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.rules import half_or_end, notice_period
from italian_payroll_engine.termination.notice.types import NoticeStart

_START = NoticeStart.FIFTEENTH_OR_MONTH_END_WITH_GAP
_D = TerminationCause.DISMISSAL


@pytest.mark.parametrize(
    ("day", "anchor"),
    [
        (date(2026, 3, 10), date(2026, 3, 15)),
        (date(2026, 3, 15), date(2026, 3, 15)),
        (date(2026, 3, 16), date(2026, 3, 31)),
        (date(2026, 2, 20), date(2026, 2, 28)),
        (date(2026, 4, 30), date(2026, 4, 30)),
    ],
)
def test_the_anchor_is_the_15th_or_the_month_end(day: date, anchor: date) -> None:
    """The day itself when it is one of them."""
    assert half_or_end(day) == anchor


@pytest.mark.parametrize(
    ("received", "months", "days", "first", "last", "added"),
    [
        (date(2026, 3, 9), 4, 0, date(2026, 3, 10), date(2026, 7, 14), 5),
        (date(2026, 3, 14), 4, 0, date(2026, 3, 15), date(2026, 7, 14), 0),
        (date(2026, 3, 19), 3, 0, date(2026, 3, 20), date(2026, 6, 30), 11),
        (date(2026, 3, 19), 3, 5, date(2026, 3, 20), date(2026, 7, 5), 11),
        (date(2026, 2, 19), 1, 0, date(2026, 2, 20), date(2026, 3, 27), 8),
    ],
)
def test_the_band_runs_from_the_anchor(
    received: date, months: int, days: int, first: date, last: date, added: int
) -> None:
    """Five band days extend June 30 to July 5, independently of the gap."""
    band = NoticeBand(levels=("1",), causes=(_D,), months=months, days=days)
    period = notice_period(band, received, _START)

    assert (period.first_day, period.last_day, period.added_days) == (
        first,
        last,
        added,
    )
