"""Agenzie marittime art. 40: notice by duties, cohort and start.

- Impiegato level 4 hired in 2022, dismissed on Tuesday 10 March 2026: one
  month from the 16th, 16 March to 15 April.
- Impiegato level 5 over ten years: 2 months 15 days when hired in 2010,
  4 months 15 days when hired in 2003 (Nota a verbale, before April 2004).
- Non-clerical staff: six working days from the first Monday after the act;
  an act of Wednesday 11 March starts it on 16 March, ending on Saturday 21
  March on a six-day week, on Monday 23 March on a five-day week.
- A resignation is half the notice: level 7 up to five years, 1 month 7
  days of notice and 1.25 monthly pays.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.rules import next_monday, notice_period
from italian_payroll_engine.termination.notice.types import NoticeStart
from italian_payroll_engine.termination.notice.workdays.rules import period_of

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.models import NoticeRules

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_IMP, _OP = WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO


def _notice() -> NoticeRules:
    rules = load_ccnl("agenzie-marittime-i481").work_rules
    assert rules is not None
    assert rules.notice is not None
    return rules.notice


@pytest.mark.parametrize(
    ("level", "months", "hired", "cause", "length", "pays"),
    [
        ("4", 48, date(2022, 1, 1), _D, (1, 0), None),
        ("5", 190, date(2010, 3, 1), _D, (2, 15), None),
        ("5", 270, date(2003, 6, 1), _D, (4, 15), None),
        ("4", 270, date(2003, 6, 1), _D, (2, 0), None),
        ("7", 48, date(2022, 1, 1), _R, (1, 7), Decimal("1.25")),
        ("5", 48, date(2022, 1, 1), _R, (0, 22), Decimal("0.75")),
        ("4", 48, date(2022, 1, 1), _R, (0, 15), None),
    ],
)
def test_the_band_of_an_impiegato(
    level: str,
    months: int,
    hired: date,
    cause: TerminationCause,
    length: tuple[int, int],
    pays: Decimal | None,
) -> None:
    """Level, service, hire cohort and cause."""
    band = _notice().band(level, cause, months, _IMP, hired)

    assert band is not None
    assert ((band.months, band.days), band.indemnity_months) == (length, pays)


def test_an_impiegato_s_notice_runs_from_the_16th() -> None:
    """Dismissed on 10 March: 16 March to 15 April."""
    rules = _notice()
    band = rules.band("4", _D, 48, _IMP, date(2022, 1, 1))
    assert band is not None

    period = period_of(band, date(2026, 3, 10), band.starts or rules.starts, None, None)

    assert (period.first_day, period.last_day) == (date(2026, 3, 16), date(2026, 4, 15))


@pytest.mark.census("agenzie-marittime-i481")
@pytest.mark.parametrize(
    ("week_days", "last"), [(6, date(2026, 3, 21)), (5, date(2026, 3, 23))]
)
def test_non_clerical_staff_count_working_days_from_monday(
    week_days: int, last: date
) -> None:
    """Six working days from Monday 16 March."""
    rules = _notice()
    band = rules.band("2", _D, 48, _OP, date(2022, 1, 1))
    assert band is not None
    assert band.starts is NoticeStart.MONDAY

    period = period_of(band, date(2026, 3, 11), band.starts, week_days, None)

    assert (period.first_day, period.last_day) == (date(2026, 3, 16), last)


@pytest.mark.parametrize(
    ("received", "monday"),
    [(date(2026, 3, 15), date(2026, 3, 16)), (date(2026, 3, 16), date(2026, 3, 23))],
)
def test_the_monday_after_the_act(received: date, monday: date) -> None:
    """From Sunday, the next day; from Monday, the next week."""
    assert next_monday(received) == monday


def test_a_calendar_band_from_monday() -> None:
    """One month from Monday 16 March ends on 15 April."""
    band = NoticeBand(
        levels=("2",),
        causes=(_D,),
        months=1,
        starts=NoticeStart.MONDAY,
    )

    period = notice_period(band, date(2026, 3, 11), NoticeStart.MONDAY)

    assert (period.first_day, period.last_day) == (date(2026, 3, 16), date(2026, 4, 15))
