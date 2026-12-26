"""The month of a worker paid by the hour whose hours the calendar gives."""

from __future__ import annotations

import calendar
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.agreement.validity.rules import rule_scope
from ccnl_engine.calendar.holiday.loaders import load_national_holidays
from ccnl_engine.compensation.proration.hourly_rules import hourly_ratio, hourly_rule
from ccnl_engine.compensation.proration.month.results import CountedHours
from ccnl_engine.compensation.proration.month.rules import month_time, worker_week
from ccnl_engine.compensation.proration.results import RunProration
from ccnl_engine.compensation.sunday_holiday.ccnl_days import day_of
from ccnl_engine.compensation.sunday_holiday.coincidence import PATRON, patron_holiday
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.event.facade import AbsenceEvent, LeaveTakenEvent

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.hourly.month.models import MonthHours
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = ["counted_month"]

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


def _weekly(request: PeriodCalculationRequest, ccnl: CCNL) -> Decimal:
    """Return the hours of the week of the worker.

    Returns:
        The contracted ones, else the full time stated, else the normal week of
        the CCNL, else that of the law (D.Lgs. 66/2003 art. 3).
    """
    stated = request.weekly_hours or request.full_time_weekly_hours
    if stated is not None:
        return stated.value
    work = ccnl.work_rules
    supplements = None if work is None else work.time_supplements
    normal = None if supplements is None else supplements.normal_week
    if normal is None:
        return _LEGAL_WEEK
    month = request.period_id
    found = normal.hours_at(request.level_code, date(month.year, month.month, 1))
    return _LEGAL_WEEK if found is None else found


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
        _weekly(request, ccnl),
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
