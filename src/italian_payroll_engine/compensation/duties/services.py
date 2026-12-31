"""Notice of higher duties that have lasted as long as gives the level."""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.duties.rules import (
    clause_in_scope,
    clause_of,
    terms_day,
)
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
        PassageTerm,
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
    clause = clause_of(ctx.contract.ccnl, ctx.request.roles)
    counted = tuple(
        d for d in ctx.request.higher_duties if d.replaces_absent is not True
    )
    if clause is None or not counted or not clause_in_scope(clause, ctx.request):
        return ()
    last = terms_day(ctx.request, ctx.run_kind)
    reached = _passage(clause, counted, last)
    return () if reached is None else (_notice(ctx, clause, *reached),)


def _passage(
    clause: HigherDutiesPay, periods: tuple[HigherDuties, ...], last: date
) -> tuple[HigherDuties, str] | None:
    """Find the completed promotion period for the applicable rule shape.

    Returns:
        The assignment and its qualifying time, or ``None`` if not yet reached.
    """
    if clause.passage_terms:
        return _by_destination(clause.passage_terms, periods, last)
    return _in_a_row(clause.passage_months, 0, periods, last) or _split(
        clause.split_passage, periods, last
    )


def _by_destination(
    terms: dict[str, PassageTerm], periods: tuple[HigherDuties, ...], last: date
) -> tuple[HigherDuties, str] | None:
    """Count only duties at the same target level toward its promotion.

    Returns:
        The first reached destination and time, or ``None`` if none qualifies.
    """
    for level in dict.fromkeys(d.level_code for d in periods):
        term = terms.get(level, terms.get("default"))
        if term is None:
            continue
        at_level = tuple(d for d in periods if d.level_code == level)
        reached = _in_a_row(term.months, term.extra_days, at_level, last)
        if reached is not None:
            return reached
        first = months_later(last + timedelta(days=1), -term.within_months)
        required = (months_later(first, term.months) - first).days + term.extra_days
        days, latest = _covered(first, last, at_level)
        if latest is not None and days >= required:
            return latest, f"{days} days in the {term.within_months}-month window"
    return None


def _in_a_row(
    months: int | None, extra_days: int, periods: tuple[HigherDuties, ...], last: date
) -> tuple[HigherDuties, str] | None:
    if months is None:
        return None
    for period in periods:
        done = months_later(period.started_on, months) + timedelta(days=extra_days - 1)
        if done <= last and (period.ended_on is None or period.ended_on >= done):
            return period, f"continuous service from {period.started_on} to {done}"
    return None


def _split(
    rule: SplitPassage | None, periods: tuple[HigherDuties, ...], last: date
) -> tuple[HigherDuties, str] | None:
    """Return the periods that exceed the months of the rule, if they do.

    The window ends with the run and the months are counted as the calendar
    days from its first day.

    Returns:
        The last period of the window and what was counted.
    """
    if rule is None:
        return None
    first = months_later(last + timedelta(days=1), -rule.within_months)
    limit = (months_later(first, rule.above_months) - first).days
    days, latest = _covered(first, last, periods)
    if latest is None or days <= limit:
        return None
    return latest, (
        f"{days} days between {first} and {last}, more than {rule.above_months} "
        f"months in {rule.within_months}"
    )


def _covered(
    first: date, last: date, periods: tuple[HigherDuties, ...]
) -> tuple[int, HigherDuties | None]:
    """Count the portions of assignments that overlap a qualifying window.

    Returns:
        Total calendar days and the last assignment that contributes.
    """
    days, latest = 0, None
    for period in periods:
        end = last if period.ended_on is None else min(last, period.ended_on)
        held = (end - max(first, period.started_on)).days + 1
        if held > 0:
            days, latest = days + held, period
    return days, latest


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
