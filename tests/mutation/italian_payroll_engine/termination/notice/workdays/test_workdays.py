"""A notice in working days: the worker's week, holidays excluded.

Acconciatura ed estetica art. 38: level 3, "20 giorni lavorativi", from any
day.  An act received on Sunday 1 February 2026 opens the notice on Monday 2
February: on a five-day week it ends on Friday 27 February (four weeks); on
a six-day week on Tuesday 24 February (three weeks and two days).  An act
received on Sunday 19 April 2026 meets Saturday 25 April and Friday 1 May:
on a six-day week both are skipped, and the twentieth day is Thursday 14
May instead of Tuesday 12 May.  The indemnity is the pay of the calendar
days the notice covers; a band in months pays its months and days.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import EmploymentPeriod, NaspiCase, WorkerCategory
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.types import NoticeStart
from italian_payroll_engine.termination.notice.workdays.rules import (
    band_months,
    period_of,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    period,
)

_TWENTY = NoticeBand(
    levels=("3",),
    causes=(TerminationCause.DISMISSAL,),
    days=20,
    working_days=True,
)
_HOLIDAYS = load_national_holidays()


@pytest.mark.parametrize(
    ("week_days", "received_on", "last"),
    [
        (5, date(2026, 2, 1), date(2026, 2, 27)),
        (6, date(2026, 2, 1), date(2026, 2, 24)),
        (None, date(2026, 2, 1), date(2026, 2, 24)),
        (6, date(2026, 4, 19), date(2026, 5, 14)),
    ],
    ids=["five_day_week", "six_day_week", "week_not_stated", "with_holidays"],
)
def test_the_working_days_of_the_worker_end_the_notice(
    week_days: int | None, received_on: date, last: date
) -> None:
    """Twenty working days from the day after the act."""
    period = period_of(
        _TWENTY, received_on, NoticeStart.DAY_AFTER, week_days, _HOLIDAYS
    )

    assert (period.first_day, period.last_day) == (
        date(received_on.year, received_on.month, received_on.day + 1),
        last,
    )


def test_the_start_of_a_band_in_working_days_follows_the_ccnl() -> None:
    """The same day, the 1st or the 16th, or the 1st or the 15th of a month."""
    same = period_of(_TWENTY, date(2026, 2, 2), NoticeStart.SAME_DAY, 5, None)
    mid = period_of(_TWENTY, date(2026, 2, 2), NoticeStart.FIRST_OR_SIXTEENTH, 5, None)
    ides = period_of(_TWENTY, date(2026, 2, 2), NoticeStart.FIRST_OR_FIFTEENTH, 5, None)
    monday = period_of(_TWENTY, date(2026, 2, 4), NoticeStart.MONDAY, 5, None)

    assert (same.first_day, mid.first_day, ides.first_day, monday.first_day) == (
        date(2026, 2, 2),
        date(2026, 2, 16),
        date(2026, 2, 15),
        date(2026, 2, 9),
    )


def test_the_months_an_indemnity_pays() -> None:
    """Working days over those of a month, else the months and days."""
    months = NoticeBand(
        levels=("3",), causes=(TerminationCause.DISMISSAL,), months=1, days=15
    )
    stated = NoticeBand(
        levels=("3",),
        causes=(TerminationCause.DISMISSAL,),
        months=2,
        indemnity_months=Decimal(3),
    )

    assert band_months(_TWENTY, 6) == Decimal(20) / Decimal(26)
    assert band_months(_TWENTY, None) == Decimal(20) / Decimal(26)
    assert band_months(_TWENTY, 5) == Decimal(20) / Decimal(22)
    assert band_months(months, 6) == Decimal(1) + Decimal(15) / Decimal(30)
    assert band_months(stated, 5) == Decimal(3)


@pytest.mark.parametrize("received", [date(2026, 2, 1), date(2026, 2, 4)])
def test_the_weekday_of_the_act_does_not_change_the_indemnity(received: date) -> None:
    """Acconciatura level 3: a Sunday or a Wednesday act pays 20/26 of 1,594.67."""
    worker = replace(
        commercio_l4(),
        ccnl_id="acconciatura-estetica-confartigianato",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(
            date(2026, 1, 1),
            received,
            TerminationCause.DISMISSAL,
            just_cause=False,
            naspi_case=NaspiCase.ORDINARY,
        ),
    )
    facts = replace(RESIDENT_ALGHERO, events=(NoticeIndemnityEvent(received),))
    result = PayrollEngine.bundled().calculate_period(
        period(worker, 2, facts=facts, payment_date=date(2026, 2, 28))
    )
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.amount == Decimal("1226.67")


@pytest.mark.parametrize(
    ("week_days", "pays"), [(5, "1.3873"), (6, "1.1561"), (None, "1.1561")]
)
def test_the_days_of_a_month_the_band_states(week_days: int | None, pays: str) -> None:
    """Thirty days of eight hours, or of six hours and forty minutes, over 173."""
    band = _TWENTY.model_copy(
        update={"days": 30, "month_working_days": Decimal("21.625")}
    )

    assert round(band_months(band, week_days), 4) == Decimal(pays)
