"""Cineaudiovisivo art. 2: the Saturday of a short week is a working day.

"Ai fini del preavviso, in caso di adozione della settimana corta, il sabato
o l'eventuale seconda giornata non lavorati saranno considerati giorni
lavorativi [...] la giornata lavorativa equivale ad 1/6 dell'orario
settimanale contrattuale" (CCNL of 23 July 2025, PDF p. 49).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.types import NoticeStart
from italian_payroll_engine.termination.notice.workdays.rules import (
    band_months,
    period_of,
)

_BAND = NoticeBand(
    levels=("3",),
    causes=(TerminationCause.DISMISSAL,),
    days=15,
    working_days=True,
    saturday_counts=True,
)


@pytest.mark.parametrize("week", [5, 6, None])
def test_the_fifteen_days_are_the_same_on_any_week(week: int | None) -> None:
    """An act of Thursday 12 March: 13-14, 16-21, 23-28 and Monday 30.

    2 + 6 + 6 + 1 = 15 days, whether or not Saturday is worked; a day is a
    sixth of a week, so 15/26 of the month.
    """
    period = period_of(_BAND, date(2026, 3, 12), NoticeStart.DAY_AFTER, week, None)

    assert (period.first_day, period.last_day) == (date(2026, 3, 13), date(2026, 3, 30))
    assert period.counted == 15
    assert period.unworked_days(date(2026, 3, 20)) == 8
    assert band_months(_BAND, week) == Decimal(15) / 26


@pytest.mark.parametrize(
    ("working", "six"), [(False, False), (True, True)], ids=["calendar", "1.2"]
)
def test_the_saturday_is_of_working_days_not_converted(
    working: bool, six: bool
) -> None:
    """Calendar days count it already; a six-day band converts instead."""
    with pytest.raises(ValidationError, match="saturday_counts is a count"):
        NoticeBand(
            levels=("3",),
            causes=(TerminationCause.DISMISSAL,),
            days=15,
            saturday_counts=True,
            working_days=working,
            six_day_week=six,
        )
