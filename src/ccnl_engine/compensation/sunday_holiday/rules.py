"""The holidays of the month on a Sunday, the daily divisor and the monthly pay.

L. 54/1977 art. 1 c. 2 moves the celebration of 4 November, no longer a
holiday, to the first Sunday of November: a CCNL that grants it the
treatment of a holiday on a Sunday pays it on that Sunday, which the
holidays of the month list under the day code ``11-04``.

L. 260/1949 art. 5 c. 3 names the Sunday of the calendar, not the worker's
rest day: case law reads it as exceptional and exhaustive, and the Ordine
dei Consulenti del Lavoro di Milano (2026, "Una proposta", sha256
e85d84f4...) asks the legislator to move it to the rest day.  A CCNL that
pays a holiday on the rest day (``on_rest_day``) adds those days to the
statutory holidays on a Sunday. A clause may also pay listed national
holidays on Saturday or on another holiday, except on a compensatory rest
day when the clause excludes it.
"""

from __future__ import annotations

import datetime as dt
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.calendar.holiday.models import easter_sunday
from ccnl_engine.compensation.sunday_holiday.coincidence import (
    PATRON,
    extra_day,
    patron_day,
    patron_holiday,
    unworked_weekdays,
)
from ccnl_engine.compensation.sunday_holiday.models import STATUTORY
from ccnl_engine.compensation.sunday_holiday.rest import RestDays
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from ccnl_engine.agreement.coverage.models import CCNLWorkRules
    from ccnl_engine.calendar.holiday.models import NationalHoliday
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.compensation.sunday_holiday.models import SundayHolidayPay
    from ccnl_engine.period.context.services import RunContext

__all__ = [
    "EASTER",
    "FOURTH_NOVEMBER",
    "STATUTORY",
    "clause_of",
    "day_divisor",
    "divisor",
    "employed",
    "hours_divisor",
    "monthly_pay",
    "rest_day",
    "sundays",
    "unsourced",
]

#: Day code of 4 November, celebrated on the first Sunday of November.
FOURTH_NOVEMBER = "11-04"
#: Day code of Easter Sunday, a holiday of some CCNLs only.
EASTER = "easter"
_NOVEMBER = 11
_SUNDAY = 6
_ZERO = Decimal(0)
#: Normal weekly hours of the law (D.Lgs. 66/2003 art. 3).
_LEGAL_WEEK = Decimal(40)
_DIVISORS = {
    DailyDivisorMethod.BY_22: Decimal(22),
    DailyDivisorMethod.BY_25: Decimal(25),
    DailyDivisorMethod.BY_26: Decimal(26),
    DailyDivisorMethod.BY_30: Decimal(30),
}


def employed(ctx: RunContext, day: dt.date) -> bool:
    """Return whether the employment covers ``day``.

    Returns:
        True without an employment period, or within it.
    """
    period = ctx.request.employment_period
    if period is None:
        return True
    return period.started_on <= day and (
        period.ended_on is None or day <= period.ended_on
    )


def _first_sunday_of_november(year: int) -> dt.date:
    first = dt.date(year, _NOVEMBER, 1)
    return first + dt.timedelta(days=(_SUNDAY - first.weekday()) % 7)


def rest_day(ctx: RunContext, clause: SundayHolidayPay | None) -> RestDays:
    """Return the weekday the clause pays a holiday on.

    Returns:
        Sunday (6) unless the clause pays the rest day, then the worker's.
    """
    if clause is None or not clause.on_rest_day:
        return RestDays(_SUNDAY)
    return RestDays(
        ctx.request.weekly_rest_day.number,
        getattr(ctx.request, "weekly_rest_days", None),
    )


def _fourth_november(year: int, clause: SundayHolidayPay | None) -> dt.date:
    if (
        clause is not None
        and clause.on_rest_day
        and not clause.fourth_november_on_sunday
    ):
        return dt.date(year, _NOVEMBER, 4)
    return _first_sunday_of_november(year)


def _patron(
    ctx: RunContext,
    clause: SundayHolidayPay | None,
    dated: list[tuple[NationalHoliday, dt.date | None]],
    rest: RestDays,
) -> list[tuple[str, dt.date]]:
    """Return the patron saint holiday of the month the clause pays, if any.

    Returns:
        ``(PATRON, date, False)`` when it falls in the month of the run,
        within the employment; else nothing.
    """
    year, month = ctx.request.period_id.year, ctx.request.period_id.month
    declared = ctx.contract.ccnl.parameters.employer_options
    stated = patron_holiday(declared, ctx.request.employer)
    day = patron_day(
        clause, stated, year, dated, rest, unworked_weekdays(clause, ctx.request)
    )
    if day is None or day.month != month or not employed(ctx, day):
        return []
    return [(PATRON, day)]


def sundays(ctx: RunContext) -> list[tuple[str, dt.date]]:
    """Return the national holidays of the month on a Sunday or the rest day.

    Returns:
        Each day code and date, within the employment: the
        holidays on a Sunday, or on the worker's rest day for a clause that
        pays it (with the statutory ones on a Sunday); in November, also 4
        November on the first Sunday of the month, or on the 4th when it is
        the rest day of such a clause (unless it keeps the Sunday); Easter
        Sunday (``easter``), no holiday with civil effects, only when the
        CCNL clause names it. For clauses extending the trigger, also
        listed national holidays on Saturday or on another national holiday,
        unless the clause excludes the non-Sunday compensatory rest day; on
        a weekday without hours of a worker paid by the hour; and
        the employer's patron saint holiday when the clause lists ``patron``.
    """
    year, month = ctx.request.period_id.year, ctx.request.period_id.month
    clause = clause_of(ctx)
    rest = rest_day(ctx, clause)
    calendar = ctx.repo.load_national_holidays().holidays
    dated = [(holiday, holiday.on(year)) for holiday in calendar]
    rest_number = RestDays(
        ctx.request.weekly_rest_day.number,
        getattr(ctx.request, "weekly_rest_days", None),
    )
    unworked = unworked_weekdays(clause, ctx.request)
    found = []
    for holiday, day in dated:
        if day is None or day.month != month:
            continue
        on_sunday = day.weekday() == _SUNDAY and holiday.day in STATUTORY
        if (
            rest.falls_on(day)
            or on_sunday
            or extra_day(clause, holiday, day, dated, rest_number, unworked)
        ) and employed(ctx, day):
            found.append((holiday.day, day))
    found.extend(_patron(ctx, clause, dated, rest))
    fourth = _fourth_november(year, clause)
    if month == _NOVEMBER and rest.falls_on(fourth) and employed(ctx, fourth):
        found.append((FOURTH_NOVEMBER, fourth))
    easter = easter_sunday(year)
    if (
        clause is not None
        and EASTER in clause.holidays
        and easter.month == month
        and rest.falls_on(easter)
        and employed(ctx, easter)
    ):
        found.append((EASTER, easter))
    return found


def clause_of(ctx: RunContext) -> SundayHolidayPay | None:
    """Return the Sunday holiday clause of the worker of the run.

    Returns:
        The clause of the legacy section for an employer of it, else of the
        worker's category when the CCNL has one, the CCNL clause otherwise;
        ``None`` without a clause, or for an unknown category on a CCNL
        that pays the categories apart; as it pays the roles of the worker
        (:meth:`~.models.SundayHolidayPay.for_roles`).
    """
    rules = ctx.contract.ccnl.work_rules
    clause = None if rules is None else rules.sunday_holidays
    legacy = None if clause is None else clause.legacy_section
    if legacy is not None and ctx.request.employer.legacy_section_applicable:
        return legacy
    if clause is not None and clause.by_category:
        category = ctx.worker_category
        clause = None if category is None else clause.by_category.get(category, clause)
    return (
        None
        if clause is None
        else clause.for_subsector(ctx.request.employer.subsector).for_roles(
            ctx.request.roles
        )
    )


def divisor(
    rules: CCNLWorkRules | None, clause: SundayHolidayPay | None
) -> Decimal | None:
    """Return the divisor of the monthly pay one holiday is paid.

    Returns:
        The divisor of the clause, else of the CCNL absences (26 without
        absence rules); ``None`` for an absence method with no divisor.
    """
    if clause is not None and clause.divisor is not None:
        return clause.divisor
    absence = None if rules is None else rules.absence_rules
    if absence is None:
        return _DIVISORS[DailyDivisorMethod.BY_26]
    return _DIVISORS.get(absence.daily_divisor_method)


def day_divisor(ctx: RunContext, clause: SundayHolidayPay | None) -> Decimal | None:
    """Return the divisor of the monthly pay of one holiday of the run.

    Returns:
        That of a worker paid by the hour whose holiday is a share of his week
        (Portieri art. 79 c. 4: "1/26 della retribuzione mensile ovvero 1/6 di
        quella settimanale"); else :func:`divisor`.
    """
    hourly = ctx.proration.hourly
    if hourly is not None and hourly.day_divisor is not None:
        return hourly.day_divisor
    return divisor(ctx.contract.ccnl.work_rules, clause)


def monthly_pay(chain: MonthlyPayChain, excluded: frozenset[str]) -> Decimal:
    """Return the monthly pay of a full month the quota divides.

    Returns:
        The minimo, the seniority and the cash allowances (individual
        elements included), with the benefits in kind of the global pay,
        but the ``excluded`` codes.
    """
    allowances = (
        v
        for a, v in chain.allowances
        if (not a.in_kind or a.in_global_pay) and a.code not in excluded
    )
    return money(chain.base + chain.seniority + sum(allowances, _ZERO))


def hours_divisor(ctx: RunContext, clause: SundayHolidayPay) -> Decimal | None:
    """Return the divisor of the monthly pay of a clause paid in hours.

    Returns:
        The hourly divisor over the hours a holiday is paid; ``None`` for a
        clause paid a daily quota, or without an hourly divisor in force.
    """
    week = None
    rules = ctx.contract.ccnl.work_rules
    if clause.week_hours_divisor is not None:
        supplements = None if rules is None else rules.time_supplements
        stated = (
            None if supplements is None else supplements.hourly_divisor_weekly_hours
        )
        week = (stated or _LEGAL_WEEK) / clause.week_hours_divisor
    hours = clause.hours or week
    level = ctx.contract.level
    series = level.hourly_divisor or ctx.contract.ccnl.parameters.hourly_divisor
    period = series.period_at(ctx.contract.tctx.competence)
    if hours is None or period is None or period.value is None:
        return None
    return Decimal(period.value) / hours


def unsourced(
    clause: SundayHolidayPay | None,
    found: list[tuple[str, dt.date]],
    *,
    unpayable: bool = False,
) -> bool:
    """Return whether a holiday of the month has no sourced treatment.

    Without a clause, a holiday outside L. 260/1949 art. 5 is open: the CCNL
    may pay it.  A clause settles every holiday: one it leaves out takes the
    law, which pays no quota for it, 4 October included (L. 151/2025 art. 1
    c. 2 adds it to art. 2, not to the holidays of art. 5).

    Returns:
        True when one holiday is open, or ``unpayable`` (a paid holiday the
        engine has no daily divisor for).
    """
    if unpayable:
        return True
    return clause is None and any(c not in STATUTORY for c, _ in found)
