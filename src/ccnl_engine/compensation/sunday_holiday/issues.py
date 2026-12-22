"""The missing facts of the holidays: the patron saint option, the days worked.

An employer that replaces the patron saint holiday with permits (Logistica
Confetra art. 60 c. 7) is owed hours the leave accrual credits on the
patron day (:mod:`ccnl_engine.leave.accrual.patron`).  A worker paid by the
hour is owed the holidays on the weekdays without hours (Lavoro domestico art.
16 c. 2), which only the work pattern tells.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.compensation.sunday_holiday.coincidence import patron_day
from ccnl_engine.compensation.sunday_holiday.rules import clause_of, employed, rest_day
from ccnl_engine.compensation.sunday_holiday.services import CAPABILITY, no_quota
from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.employer.option.models import PATRON_PERMITS
from ccnl_engine.employer.option.rules import option_issue, option_unknown

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

__all__ = ["holiday_issues", "patron_option_issue"]


def holiday_issues(ctx: RunContext) -> tuple[CalculationIssue | None, ...]:
    """Return the issues of the holidays of the run, in a fixed order.

    Returns:
        The patron option and the weekdays worked, each ``None`` when not
        raised.
    """
    return patron_option_issue(ctx), _weekdays_issue(ctx)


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
