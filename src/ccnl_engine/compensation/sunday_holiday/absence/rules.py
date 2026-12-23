"""A holiday on a Sunday worked, in a sickness or a work injury.

Turismo art. 127 c. 4 owes "una giornata di retribuzione contrattuale" to "tutto
il personale assente nelle giornate di festività, per riposo settimanale, per
malattia, infortunio".  The engine counts the days of an absence from Monday to
Saturday whatever the weekly rest is: for a worker who rests on another day
the Sunday is a working day of the absence it does not price, and the run is
short of what the day lacks to a whole one.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.inputs import WorkInjuryEvent
from ccnl_engine.compensation.sunday_holiday.posting import CAPABILITY
from ccnl_engine.compensation.sunday_holiday.rules import (
    STATUTORY,
    clause_of,
    employed,
    sundays,
)
from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.sickness.holiday.rules import sunday_target_holidays
from ccnl_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.sickness.holiday.models import SicknessHoliday

__all__ = ["SUNDAY_UNPRICED", "sunday_in_absence_issue"]

#: Code of a holiday on a Sunday of an absence the run leaves short.
SUNDAY_UNPRICED = "sunday_holiday_in_absence_unpriced"
_SUNDAY = 6


def _target(ctx: RunContext, event: object) -> SicknessHoliday | None:
    """Return the holiday clause of the absence ``event``, if it is one.

    Returns:
        The one of the sickness or of the injury rules of the worker.
    """
    work = ctx.contract.ccnl.work_rules
    if work is None:
        return None
    if isinstance(event, SicknessEpisode):
        rules = work.sickness_rules
        return None if rules is None else rules.holiday
    injury = None if work.insured_absence is None else work.insured_absence.injury
    if injury is None or not isinstance(event, WorkInjuryEvent):
        return None
    return injury.holiday


def _paid_apart(ctx: RunContext) -> frozenset[date]:
    """Return the Sundays of the month the holiday quota pays on their own.

    Returns:
        The statutory ones, or those the clause of the CCNL lists.
    """
    clause = clause_of(ctx)
    return frozenset(
        day
        for code, day in sundays(ctx)
        if code in (STATUTORY if clause is None else clause.holidays_on(day))
    )


def sunday_in_absence_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the issue of a holiday on a Sunday worked, lost in an absence.

    Returns:
        A blocking, incomplete issue that names the days and the clause when
        a worker with another weekly rest is sick or injured on a holiday
        that falls on a Sunday of the month, within the employment, that the
        clause of the absence pays and the holiday quota does not; else
        ``None``.
    """
    if ctx.request.weekly_rest_day.number == _SUNDAY:
        return None
    period = ctx.request.period_id
    calendar = ctx.repo.load_national_holidays()
    apart = _paid_apart(ctx)
    lost: dict[date, str] = {}
    for event in ctx.request.events:
        target = _target(ctx, event)
        if target is None or not isinstance(event, SicknessEpisode | WorkInjuryEvent):
            continue
        location = target.provenance.location
        section = None if location is None else location.section
        for day in sunday_target_holidays(
            target, calendar, period.year, ctx.request.employer
        ):
            if (
                (day.year, day.month) == (period.year, period.month)
                and day not in apart
                and employed(ctx, day)
                and event.within(day, day) is not None
            ):
                lost[day] = section or "the CCNL"
    if not lost:
        return None
    days = ", ".join(day.isoformat() for day in sorted(lost))
    clauses = "; ".join(sorted(set(lost.values())))
    return CalculationIssue(
        code=SUNDAY_UNPRICED,
        capability=CAPABILITY,
        message=(
            f"holiday on a Sunday in a sickness or work injury ({days}) of a "
            f"worker whose weekly rest is another day: {clauses} owes a whole day "
            "of pay, and the run counts the absence from Monday to Saturday and "
            "does not price that Sunday; what the day lacks to a whole one, up to "
            "the daily pay, is missing"
        ),
        status=CalculationStatus.INCOMPLETE,
        cause=IssueCause.RULE,
    )
