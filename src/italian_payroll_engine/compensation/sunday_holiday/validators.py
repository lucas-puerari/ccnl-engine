"""The missing facts of the holiday quota: patron, section, days worked.

An employer that replaces the patron saint holiday with permits (Logistica
Confetra art. 60 c. 7) is owed hours the leave accrual credits on the
patron day (:mod:`italian_payroll_engine.leave.accrual.patron.rules`).

A CCNL can pay the coincidences of the holidays by the section of the
employer: Logistica art. 60 c. 2 a 22nd of the pay for a Saturday, a Sunday
or another holiday, art. 71 c. 2 (Sezione seconda) a 26th for a Sunday only.

A worker paid by the hour is owed the holidays on the weekdays without hours
(Lavoro domestico art. 16 c. 2), which only the work pattern tells.

The patron saint day is a fact of the place of work: a clause that pays it on
a Sunday (Metalmeccanici art. 9 lett. c) pays nothing for a day not stated,
and the run says so.
"""

from __future__ import annotations

import calendar as months
import datetime as dt
from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.sunday_holiday.banked.rules import (
    banked_day_issue,
)
from italian_payroll_engine.compensation.sunday_holiday.coincidence.rules import (
    PATRON,
    patron_day,
    unworked_weekdays,
)
from italian_payroll_engine.compensation.sunday_holiday.further.rules import (
    former_day_issue,
)
from italian_payroll_engine.compensation.sunday_holiday.models import STATUTORY
from italian_payroll_engine.compensation.sunday_holiday.rules import (
    clause_of,
    employed,
    rest_day,
    sundays,
)
from italian_payroll_engine.compensation.sunday_holiday.services import (
    CAPABILITY,
    no_quota,
    sunday_holiday,
)
from italian_payroll_engine.compensation.sunday_holiday.suspension.rules import (
    suspension_issue,
)
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employer.option.models import PATRON_HOLIDAY, PATRON_PERMITS
from italian_payroll_engine.employer.option.rules import (
    option_choice,
    option_issue,
    option_unknown,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["patron_option_issue", "sunday_holiday_issues"]

_SECTION_FACT = "legacy_section_applicable"


def patron_option_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing-fact issue of a patron holiday whose fate is open.

    Returns:
        An incomplete issue naming the option when the CCNL lets the
        employer replace the patron saint holiday with permits, fixes no
        default, the employer states no choice and the clause would pay the
        coincidence of the patron day in the month of the run; else
        ``None``.
    """
    employer = ctx.request.employer
    declared = ctx.contract.ccnl.parameters.employer_options
    if not option_unknown(declared, employer.options, PATRON_PERMITS):
        return None
    clause = clause_of(ctx)
    period = ctx.request.period_id
    calendar = ctx.repo.load_national_holidays().holidays
    dated = [(holiday, holiday.on(period.year)) for holiday in calendar]
    day = patron_day(
        clause, employer.patron_saint_day, period.year, dated, rest_day(ctx, clause)
    )
    if day is None or day.month != period.month or not employed(ctx, day):
        return None
    return option_issue(
        PATRON_PERMITS,
        CAPABILITY,
        "the coincidence quota of the patron saint holiday is left out",
    )


def _patron_day_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a patron saint day the employer does not state.

    Returns:
        A notice naming ``patron_saint_day`` when the clause pays the patron
        saint holiday on some day of the month within the employment; else
        ``None``, also on an extra-month run, for a worker paid the holidays
        as hours and where the employer replaces the holiday with permits.
    """
    clause, employer = clause_of(ctx), ctx.request.employer
    if clause is None or no_quota(ctx) or employer.patron_saint_day is not None:
        return None
    declared = ctx.contract.ccnl.parameters.employer_options
    choice = option_choice(declared, employer.options, PATRON_PERMITS)
    if choice not in {None, PATRON_HOLIDAY}:
        return None
    year, month = ctx.request.period_id.year, ctx.request.period_id.month
    calendar = ctx.repo.load_national_holidays().holidays
    dated = [(holiday, holiday.on(year)) for holiday in calendar]
    rest, unworked = rest_day(ctx, clause), unworked_weekdays(clause, ctx.request)
    last = months.monthrange(year, month)[1]
    if not any(
        PATRON in clause.holidays_on(day)
        and employed(ctx, day)
        and patron_day(clause, f"{day:%m-%d}", year, dated, rest, unworked)
        for day in (dt.date(year, month, n) for n in range(1, last + 1))
    ):
        return None
    return CalculationIssue(
        code="patron_saint_day_unknown",
        capability=CAPABILITY,
        message=(
            "the CCNL pays a further quota for the patron saint holiday of the "
            "place of work on a Sunday, or on the other days its clause names, "
            "and the day is not stated: the run pays none; state "
            "EmployerProfile.patron_saint_day"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="patron_saint_day",
        blocks=False,
    )


def _section_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing-fact issue of a quota that depends on the section.

    Returns:
        An incomplete issue when the employer does not state its section and
        the clause of the legacy one would pay another amount in the run;
        ``None`` when it states it or both clauses pay the same.
    """
    clause = clause_of(ctx)
    employer = ctx.request.employer
    if (
        clause is None
        or clause.legacy_section is None
        or employer.legacy_section_applicable is not None
    ):
        return None
    legacy = replace(employer, legacy_section_applicable=True)
    other = replace(ctx, request=replace(ctx.request, employer=legacy))
    # The pay of ``other`` still holds the elements of the section in force: its
    # quota only tells that the clauses differ, and is not an amount to show.
    paid = sunday_holiday(ctx).amount
    if paid == sunday_holiday(other).amount:
        return None
    return CalculationIssue(
        code="missing_fact",
        capability=CAPABILITY,
        message=(
            "the CCNL pays the holidays of the month on a Saturday, a Sunday "
            "or another holiday by the section of the employer "
            f"(EmployerProfile.{_SECTION_FACT}), which is not stated: the run "
            f"pays {paid}, the quota of the section in force, where the legacy "
            "one owes another amount or none"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=_SECTION_FACT,
        cause=IssueCause.FACT,
    )


def _weekdays_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a holiday that may fall on a day without hours.

    Returns:
        A notice naming ``work_pattern`` in a month with a listed holiday
        from Monday to Saturday, for a level paid by the hour whose hours of
        each weekday are not stated; else ``None``, also on an extra-month run.
    """
    request, clause = ctx.request, clause_of(ctx)
    pattern = request.work_pattern
    if (
        clause is None
        or no_quota(ctx)
        or request.level_code not in clause.unworked_day_levels
        or (pattern is not None and pattern.weekday_hours is not None)
    ):
        return None
    period = request.period_id
    calendar = ctx.repo.load_national_holidays().holidays
    days = [
        day
        for holiday in calendar
        if holiday.day in clause.holidays
        and (day := holiday.on(period.year)) is not None
        and day.month == period.month
        and day.weekday() != 6
        and employed(ctx, day)
    ]
    if not days:
        return None
    listed = ", ".join(day.isoformat() for day in days)
    return CalculationIssue(
        code="holiday_weekdays_unknown",
        capability=CAPABILITY,
        message=(
            f"the CCNL pays the hourly worker a holiday on a day without hours "
            f"too, and the hours of each weekday are not stated: {listed} is "
            "taken as a day worked, inside the pay of the month; state "
            "Employment.work_pattern"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="work_pattern",
        blocks=False,
    )


def _shift_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a contractual holiday owed to the day workers alone.

    Returns:
        A notice in a month whose Sunday holds a holiday the clause pays but
        to the holders of ``statutory_only_roles``: naming ``roles`` when they
        are not stated, else on the rest day a holder takes in its place;
        ``None`` for any other worker and on an extra-month run.
    """
    work, roles = ctx.contract.ccnl.work_rules, ctx.request.roles
    whole = None if work is None else work.sunday_holidays
    if whole is None or not whole.statutory_only_roles or no_quota(ctx):
        return None
    shifts = whole.statutory_only_roles
    if roles is not None and roles.isdisjoint(shifts):
        return None
    days = [
        day.isoformat()
        for code, day in sundays(ctx)
        if code in whole.holidays_on(day) and code not in STATUTORY
    ]
    if not days:
        return None
    named = f"the CCNL pays {', '.join(days)}, a holiday on a Sunday, "
    named += f"but to the shift workers ({', '.join(shifts)}): "
    unstated = roles is None
    message = (
        "the roles of the worker are not stated and the run pays the day; "
        "state Employment.roles (an empty set for none)"
        if unstated
        else "the run pays no day; where the CCNL gives a rest day in its "
        "place (Chimica art. 12: the turni 3x5 and 3x6 with night work, not "
        "those of the Lubrificanti e GPL) the run does not credit it: count "
        "it in the leave of the worker"
    )
    return CalculationIssue(
        code="sunday_holiday_shift_unknown" if unstated else "sunday_holiday_rest_day",
        capability=CAPABILITY,
        message=named + message,
        status=CalculationStatus.PROVISIONAL,
        fact="roles" if unstated else None,
        cause=IssueCause.FACT if unstated else IssueCause.CONDITION,
        blocks=False,
    )


def sunday_holiday_issues(ctx: RunContext) -> tuple[CalculationIssue | None, ...]:
    """Return the missing facts of the holiday quota of the run.

    Returns:
        The patron option and day, the section, the weekdays worked, the
        shifts, the reason of an absence, the former festivities, the
        banked rest days, each ``None`` where absent.
    """
    suspension = former = banked = None
    if not no_quota(ctx):
        clause = clause_of(ctx)
        events = ctx.request.events
        suspension = suspension_issue(clause, sundays(ctx), events, CAPABILITY)
        former = former_day_issue(ctx, clause, CAPABILITY)
        banked = banked_day_issue(ctx, clause, CAPABILITY)
    return (
        patron_option_issue(ctx),
        _patron_day_issue(ctx),
        _section_issue(ctx),
        _weekdays_issue(ctx),
        _shift_issue(ctx),
        suspension,
        former,
        banked,
    )
