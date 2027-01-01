"""What a run says of the days a fixed-term worker's injury is topped up for."""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.probation.rules import law_alone
from italian_payroll_engine.absence.insured.term.rules import first_day
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.fixed_term.continuity.rules import (
    short_service_notice,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
    from italian_payroll_engine.absence.insured.injury.models import InjuryRules
    from italian_payroll_engine.absence.insured.services import InsuredTerms

__all__ = ["DAYS_UNKNOWN", "term_issues", "with_certified_streak"]

#: The days topped up earlier in the year are not stated and could pass the limit.
DAYS_UNKNOWN = "injury_top_up_days_unknown"
_FACT = "top_up_days_in_year"
_INJURY = "workplace_injury"


def _days(first: date, last: date) -> int:
    return max((last - first).days + 1, 0)


def _unknown(limit: int) -> CalculationIssue:
    return CalculationIssue(
        code=DAYS_UNKNOWN,
        message=(
            f"the CCNL tops up the injuries of a fixed-term worker for {limit} days a "
            "year and those of earlier injuries of the year are not stated: they count "
            f"as none; set WorkInjuryEvent.{_FACT}"
        ),
        status=CalculationStatus.INCOMPLETE,
        capability=_INJURY,
        cause=IssueCause.FACT,
        fact=_FACT,
    )


def with_certified_streak(
    rules: InjuryRules | None, terms: InsuredTerms, event: WorkInjuryEvent
) -> tuple[InjuryRules | None, tuple[CalculationIssue, ...]]:
    """Apply an explicit work-streak condition to the fixed-term supplement.

    Returns:
        The applicable rule and a notice if an eligible streak is uncertified.
    """
    if rules is None or rules.fixed_term is None or not rules.integration_bands:
        return rules, ()
    minimum = rules.fixed_term.continuous_work_days
    if not minimum or terms.permanent or terms.apprentice:
        return rules, ()
    worked = event.continuous_work_days_before
    if worked is not None:
        return (rules if worked >= minimum else law_alone(rules)), ()
    return law_alone(rules), (
        CalculationIssue(
            code="injury_work_streak_unknown",
            message=f"The contractual injury supplement requires {minimum} consecutive "
            "worked days with the same employer. State continuous_work_days_before.",
            status=CalculationStatus.PROVISIONAL,
            capability=_INJURY,
            cause=IssueCause.FACT,
            fact="continuous_work_days_before",
        ),
    )


def term_issues(
    rules: InjuryRules | None, terms: InsuredTerms, event: WorkInjuryEvent, last: date
) -> tuple[CalculationIssue, ...]:
    """Return what the top-up of a fixed-term worker leaves to the caller.

    Args:
        rules: The injury rules of the worker (:func:`.rules.fixed_term_rules`).
        terms: Rules and facts of the run.
        event: The injury.
        last: Last day of it the run pays.

    Returns:
        The missing days of earlier injuries, when they could pass the limit of
        the year with those of this one; and the notice of a worker who may not
        have the days of work the clause asks; nothing for the other workers.
    """
    clause = None if rules is None else rules.fixed_term
    if rules is None or clause is None or terms.period is None:
        return ()
    if not rules.integration_bands:
        return ()
    if terms.permanent or terms.apprentice:
        return ()
    hired = terms.period.started_on
    start = first_day(rules, clause, hired, event.injury_on)
    if last < start:
        return ()
    issues = short_service_notice(hired, start, clause.from_day, _INJURY)
    entitled = hired + timedelta(days=clause.from_day - 1)
    year = event.injury_on.year
    earliest = max(date(year, 1, 1), entitled)
    possible = _days(earliest, event.injury_on - timedelta(days=1))
    needed = min(_days(start, last), clause.annual_max_days)
    limit = clause.annual_max_days
    asked = event.top_up_days_in_year is None and last.year == year
    if asked and possible and possible + needed > limit:
        return (_unknown(limit), *issues)
    return issues
