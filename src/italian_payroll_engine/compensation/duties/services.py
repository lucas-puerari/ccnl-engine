"""Notice of higher duties that have lasted as long as gives the level."""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.duties.rules import clause_of, terms_day
from italian_payroll_engine.compensation.entry.service.rules import months_later
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.duties.inputs import FEATURE

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.compensation.duties.models import (
        HigherDutiesPay,
        SplitPassage,
    )
    from italian_payroll_engine.employment.duties.inputs import HigherDuties
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["DUTIES_PASSAGE_REACHED", "duties_issues"]

#: Notice of higher duties past the time after which the level is acquired.
DUTIES_PASSAGE_REACHED = "higher_duties_passage_reached"


def duties_issues(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Return the notice of higher duties that have given the level.

    A period stated as the replacement of an absent worker counts for
    nothing; one that does not say it counts, and the notice asks.

    Returns:
        One notice that does not block, for the time in a row or for the
        periods added up, once the run reaches it; none before, nor on a
        CCNL that sets no such time.
    """
    clause = clause_of(ctx.contract.ccnl)
    counted = tuple(
        d for d in ctx.request.higher_duties if d.replaces_absent is not True
    )
    if clause is None or not counted:
        return ()
    last = terms_day(ctx.request, ctx.run_kind)
    reached = _in_a_row(clause, counted, last) or _split(
        clause.split_passage, counted, last
    )
    return () if reached is None else (_notice(ctx, clause, *reached),)


def _in_a_row(
    clause: HigherDutiesPay, periods: tuple[HigherDuties, ...], last: date
) -> tuple[HigherDuties, str] | None:
    months = clause.passage_months
    for period in periods:
        done = months_later(period.started_on, months) - timedelta(days=1)
        if done <= last and (period.ended_on is None or period.ended_on >= done):
            return period, f"{months} months in a row, {period.started_on} to {done}"
    return None


def _split(
    rule: SplitPassage, periods: tuple[HigherDuties, ...], last: date
) -> tuple[HigherDuties, str] | None:
    """Return the periods that exceed the months of the rule, if they do.

    The window ends with the run and the months are counted as the calendar
    days from its first day.

    Returns:
        The last period of the window and what was counted.
    """
    first = months_later(last + timedelta(days=1), -rule.within_months)
    limit = (months_later(first, rule.above_months) - first).days
    days, latest = 0, None
    for period in periods:
        end = last if period.ended_on is None else min(last, period.ended_on)
        held = (end - max(first, period.started_on)).days + 1
        if held > 0:
            days, latest = days + held, period
    if latest is None or days <= limit:
        return None
    return latest, (
        f"{days} days between {first} and {last}, more than {rule.above_months} "
        f"months in {rule.within_months}"
    )


def _notice(
    ctx: RunContext, clause: HigherDutiesPay, period: HigherDuties, time: str
) -> CalculationIssue:
    own, level = ctx.request.level_code, period.level_code
    asks = (
        ""
        if period.replaces_absent is False
        else "; the time counts for nothing when the worker stands in for one "
        "absent who keeps the job: state HigherDuties.replaces_absent"
    )
    return CalculationIssue(
        code=DUTIES_PASSAGE_REACHED,
        capability=FEATURE,
        message=(
            f"the worker of level {own} has done the duties of level {level} for "
            f"{time}: the CCNL gives the level{asks}. The amounts shown keep level "
            f"{own} with the difference: state level {level} from that day "
            "(EmploymentChange) and end the period the day before"
        ),
        status=CalculationStatus.FINAL,
        source=clause.provenance.location,
        cause=IssueCause.CONDITION,
        blocks=False,
    )
