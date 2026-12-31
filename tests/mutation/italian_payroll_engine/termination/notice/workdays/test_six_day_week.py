"""Alimentari PMI art. 58: operai notice in days of a six-day week.

"6 giorni (40 ore) fino al 5° anno [...]; in caso di distribuzione
dell'orario di lavoro settimanale su 5 giorni, i giorni di preavviso sopra
indicati saranno riproporzionati in ragione del coefficiente 1,2 fermi
restando i valori orari": on five days 6 / 1.2 = 5 days of 8 hours, the
same 40 hours, so the same indemnity, 6/26 of the month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.types import NoticeStart
from italian_payroll_engine.termination.notice.workdays.rules import (
    band_months,
    period_of,
)
from tests.mutation.italian_payroll_engine.termination.notice.test_handlers import (
    _march,
)

_BAND = NoticeBand(
    levels=("5",),
    causes=(TerminationCause.DISMISSAL,),
    days=9,
    working_days=True,
    six_day_week=True,
)


@pytest.mark.parametrize("week", [6, 5])
def test_nine_days_are_seven_and_a_half_on_five(week: int) -> None:
    """From Tuesday 3 March to Thursday 12 on either week.

    Nine days of a six-day week, Saturday 7 included; 7.5 of a five-day
    week, the half day on Thursday 12 (nine would run to Friday 13).
    """
    period = period_of(_BAND, date(2026, 3, 2), NoticeStart.DAY_AFTER, week, None)

    assert (period.first_day, period.last_day) == (date(2026, 3, 3), date(2026, 3, 12))
    assert band_months(_BAND, week) == Decimal(9) / 26


def test_a_six_day_week_counts_working_days() -> None:
    """The coefficient divides working days only."""
    with pytest.raises(ValidationError, match="six_day_week is a count"):
        NoticeBand(
            levels=("5",),
            causes=(TerminationCause.DISMISSAL,),
            days=6,
            six_day_week=True,
        )


@pytest.mark.parametrize("week", [5, 6])
def test_the_operaio_indemnity_is_the_same_on_five_and_six_days(week: int) -> None:
    """No notice worked: the pay of 40 hours, 6/26 of the month, either week."""
    decisions, _ = _march(
        "alimentari-pmi-unionalimentari",
        "5",
        WorkerCategory.OPERAIO,
        TerminationCause.DISMISSAL,
        date(2026, 3, 2),
        date(2026, 3, 2),
        full_time_week_days=week,
    )

    assert decisions[0] == ("notice_indemnity_due", Decimal("564.86"))
