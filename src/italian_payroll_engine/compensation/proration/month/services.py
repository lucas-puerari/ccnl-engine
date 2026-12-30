"""The month of a worker paid by the hour whose hours the calendar gives."""

from __future__ import annotations

import calendar
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.compensation.proration.hourly.rules import (
    hourly_ratio,
    hourly_rule,
)
from italian_payroll_engine.compensation.proration.month.results import CountedHours
from italian_payroll_engine.compensation.proration.month.rules import (
    month_time,
    worker_week,
)
from italian_payroll_engine.compensation.proration.results import RunProration
from italian_payroll_engine.compensation.sunday_holiday.ccnl_days.rules import day_of
from italian_payroll_engine.compensation.sunday_holiday.coincidence.rules import (
    PATRON,
    patron_holiday,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import AbsenceEvent, LeaveTakenEvent

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.hourly.month.models import MonthHours
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["counted_month", "covers_working_days"]

_LEGAL_WEEK = Decimal(40)


def _holidays(request: PeriodCalculationRequest, ccnl: CCNL) -> frozenset[date]:
    """Return the holidays of the year the CCNL pays.

    Returns:
        Those its holiday clause lists, the patron saint of the employer when
        stated; the national holidays without a clause.
    """
    year = request.period_id.year
    dated = [(h.day, h.on(year)) for h in load_national_holidays().holidays]
    patron = patron_holiday(ccnl.parameters.employer_options, request.employer)
    if patron is not None:
        dated.append((PATRON, day_of(patron, year)))
    work = ccnl.work_rules
    clause = None if work is None else work.sunday_holidays
    return frozenset(
        day
        for code, day in dated
        if day is not None
        and (code != PATRON if clause is None else code in clause.holidays_on(day))
    )


def _weekly(request: PeriodCalculationRequest) -> Decimal:
    """Return the hours of the week of the worker.

    Returns:
        The contracted ones, else the full time the run knows, else the normal
        week of the law, 40 hours (D.Lgs. 66/2003 art. 3 c. 1).
    """
    stated = request.weekly_hours or request.full_time_weekly_hours
    return _LEGAL_WEEK if stated is None else stated.value


def covers_working_days(
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    span: tuple[date, date],
    *,
    week_days: int | None = None,
) -> bool:
    """Check dates outside ``span`` using the stated or alternate week length.

    Returns:
        Whether all scheduled non-holiday days are in ``span``.
    """
    first, last = span
    start = first.replace(day=1)
    end = calendar.monthrange(first.year, first.month)[1]
    week = worker_week(
        request.work_pattern,
        _weekly(request),
        week_days or request.full_time_week_days,
        request.weekly_rest_day.number,
    )
    holidays = _holidays(request, ccnl)
    outside = (*range(first.day - 1), *range(last.day, end))
    return not any(
        day.weekday() in week.hours and day not in holidays
        for day in (start + timedelta(days=offset) for offset in outside)
    )


def _reject_rate(request: PeriodCalculationRequest) -> None:
    """Reject an unpaid absence with a rate of the caller.

    Raises:
        InvalidInputError: The hours of an absence are left out of the hours
            to pay, whatever each would deduct.
    """
    for i, event in enumerate(request.events):
        if isinstance(event, AbsenceEvent) and event.hourly_rate is not None:
            msg = (
                "the CCNL pays the worker by the hour: an absence takes its hours "
                "off those to pay, without an hourly_rate"
            )
            raise InvalidInputError(
                msg, field=f"PeriodFacts.events[{i}]", feature="base_salary"
            )


def counted_month(
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    rules: MonthHours,
    span: tuple[date, date] | None,
) -> RunProration:
    """Return the month of a worker paid the hours of the calendar.

    Args:
        request: The period request.
        ccnl: The CCNL of the run.
        rules: How the hours are counted.
        span: Employed days of a partly employed month.

    Returns:
        The hours the caller states, else those counted, with the holidays.
    """
    _reject_rate(request)
    month = request.period_id
    last = calendar.monthrange(month.year, month.month)[1]
    first = date(month.year, month.month, 1)
    name = f"ccnl/{ccnl.meta.ccnl_id}" if ccnl.ruleset is None else ccnl.ruleset.id
    with rule_scope(ruleset=ccnl.meta.ccnl_id, feature="base_salary"):
        divisor = ccnl.parameters.hourly_divisor.value_at(first)
    week = worker_week(
        request.work_pattern,
        _weekly(request),
        request.full_time_week_days,
        request.weekly_rest_day.number,
    )
    month_days = first, first.replace(day=last)
    holidays = _holidays(request, ccnl)
    time = month_time(span or month_days, week, holidays, request.events)
    full = month_time(month_days, week, holidays, ())
    tasks = ccnl.parameters.task_allowances
    stated = request.ordinary_hours_worked
    holiday_day = week.total / rules.holiday_week_days
    basis = CountedHours(
        time.hours if stated is None else stated.value,
        divisor * hourly_ratio(request.weekly_hours, request.full_time_weekly_hours),
        holiday_day * time.holidays,
        week=week,
        holiday_day=holiday_day,
        calendar=time.hours,
        stated=stated is not None,
        leave=any(isinstance(e, LeaveTakenEvent) for e in request.events),
        kept=time.kept + holiday_day * time.kept_holidays,
        base_places=rules.base_places,
        whole=full.hours + holiday_day * full.holidays,
        monthly=frozenset(() if tasks is None else (t.code for t in tasks.tasks)),
    )
    return RunProration(
        span=span,
        rules=(
            (f"{name}:hourly_pay.month", rules.provenance),
            hourly_rule(ccnl, name, first)[1],
            (f"{name}:hourly_pay.month.holiday_week_days", rules.holiday_provenance),
        ),
        source=rules.provenance.location,
        hourly=basis,
    )
