"""A weekly notice pays the missing hours, not a calendar-day fraction."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.band.services import schedule_issue
from italian_payroll_engine.termination.notice.rules import NoticePeriod
from italian_payroll_engine.termination.notice.services import NoticeTerms
from italian_payroll_engine.termination.notice.week.pay.rules import (
    pay_basis,
    scheduled_hours,
)

_D = TerminationCause.DISMISSAL
_BAND = NoticeBand(levels=("1",), causes=(_D,), days=14, scheduled_hours=True)
_PATTERN = WorkPattern(weekday_hours=tuple(map(Decimal, (4, 9, 3, 0, 0, 0, 0))))
_TERMS = NoticeTerms(
    rules=None,
    level="1",
    seniority=None,
    ended_on=None,
    ended_by=_D,
    just_cause=False,
    permanent=True,
    monthly=Decimal(800),
    month_hours=Decimal(80),
    yearly_payments=Decimal(13),
    rule="notice",
    rule_version="1",
    work_pattern=_PATTERN,
)
_PERIOD = NoticePeriod(date(2026, 3, 9), date(2026, 3, 22), _BAND)


@pytest.mark.parametrize(("end_day", "missing"), [(8, 32), (9, 28), (10, 19), (22, 0)])
def test_day_before_on_and_after_start(end_day: int, missing: int) -> None:
    """Four hours on Monday and nine on Tuesday, rather than equal days."""
    assert pay_basis(_PERIOD, _TERMS, date(2026, 3, end_day)) == (
        Decimal("0.4"),
        Decimal(missing),
        Decimal(32),
    )


def test_whole_days_keep_their_old_basis() -> None:
    """An ordinary band still uses counted days and the calendar divisor."""
    band = _BAND.model_copy(update={"scheduled_hours": False})
    assert pay_basis(replace(_PERIOD, band=band), _TERMS, date(2026, 3, 9)) == (
        Decimal(14) / 30,
        Decimal(13),
        Decimal(14),
    )


def test_hours_exclude_national_holidays_absences_and_idle_months() -> None:
    """Easter Monday, suspended Tuesday and idle May supply no hours."""
    period = replace(_PERIOD, absences=((date(2026, 4, 7), date(2026, 4, 7)),))
    terms = replace(
        _TERMS,
        holidays=load_national_holidays(),
        work_pattern=replace(_PATTERN, months=frozenset({4})),
    )
    assert scheduled_hours(period, terms, date(2026, 4, 6), date(2026, 4, 8)) == 3
    assert scheduled_hours(period, terms, date(2026, 5, 4), date(2026, 5, 6)) == 0


def test_term_limit_is_applied_to_the_missing_hours() -> None:
    """The nominal value stays the whole period, but only two days are payable."""
    period = replace(_PERIOD, ends_by=date(2026, 3, 10))
    assert pay_basis(period, _TERMS, date(2026, 3, 8)) == (
        Decimal("0.4"),
        Decimal(13),
        Decimal(32),
    )


@pytest.mark.parametrize("pattern", [None, WorkPattern(months=frozenset({3}))])
def test_missing_weekday_hours_are_named(pattern: WorkPattern | None) -> None:
    """Monthly scheduling alone cannot price missing working hours."""
    issue = schedule_issue(_BAND, replace(_TERMS, work_pattern=pattern))
    assert issue is not None
    assert issue.issues[0].code == "notice_work_pattern_unknown"
    assert schedule_issue(_BAND, _TERMS) is None
    assert (
        schedule_issue(_BAND.model_copy(update={"scheduled_hours": False}), _TERMS)
        is None
    )


@pytest.mark.parametrize(
    "fields",
    [
        {"days": 13},
        {"months": 1},
        {"working_days": True},
        {"days_per_year": 10},
        {"annual_steps": {"after_months": 0, "days_per_year": 1, "cap_months": 1}},
        {"notice_divisor": 2},
        {"indemnity_months": 2},
    ],
)
def test_only_whole_unmodified_weeks_can_price_scheduled_hours(
    fields: dict[str, object],
) -> None:
    """Calendar weeks cannot be combined with conflicting length or pay rules."""
    with pytest.raises(ValidationError, match="whole calendar weeks"):
        NoticeBand.model_validate({**_BAND.model_dump(), **fields})


@pytest.mark.parametrize(("ended", "missing"), [(31, 7), (1, 6), (7, 0)])
def test_a_conventional_40_hour_week_does_not_need_a_shift_pattern(
    ended: int, missing: int
) -> None:
    """The nominal quota uses the full-time divisor, not the worker's 87."""
    band = NoticeBand(levels=("1",), causes=(_D,), days=7, indemnity_hours=Decimal(40))
    period = NoticePeriod(date(2026, 4, 1), date(2026, 4, 7), band)
    terms = replace(
        _TERMS,
        work_pattern=None,
        month_hours=Decimal(87),
        full_time_month_hours=Decimal(174),
        holidays=load_national_holidays(),
    )
    day = date(2026, 3, 31) if ended == 31 else date(2026, 4, ended)
    assert pay_basis(period, terms, day) == (
        Decimal(40) / 174,
        Decimal(missing),
        Decimal(7),
    )
