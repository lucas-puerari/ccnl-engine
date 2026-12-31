"""The day an exit during the probation is paid to."""

from __future__ import annotations

import calendar
from datetime import timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.sickness.window.rules import months_after

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.compensation.probation_exit.models import (
        ProbationExitPay,
    )
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod

__all__ = ["clause_pay_end", "owed_clause", "paid_until", "probation_unknown"]

_HALF = 15
#: The input that states each fact the clause may miss.
_INPUTS = {
    "probation_until": (
        "EmploymentPeriod.probation_until if the worker was on probation"
    ),
    "category": "Employment.category",
    "roles": "Employment.roles, empty for none",
    "ended_by": "EmploymentPeriod.ended_by",
}


def _holds(
    clause: ProbationExitPay,
    category: WorkerCategory | None,
    roles: frozenset[str] | None,
) -> bool | None:
    """Return whether the clause is for a worker of the category and roles.

    Returns:
        ``None`` when a fact not stated could make it so.
    """
    if not clause.categories or category in clause.categories:
        return True
    if roles is not None and not roles.isdisjoint(clause.roles):
        return True
    unknown = category is None or (clause.roles and roles is None)
    return None if unknown else False


def owed_clause(
    clause: ProbationExitPay | None,
    period: EmploymentPeriod | None,
    last: date,
    level_code: str,
    category: WorkerCategory | None,
    roles: frozenset[str] | None = None,
) -> ProbationExitPay | None:
    """Return the clause when the exit is one it may pay.

    Logistica art. 5 cc. 5-6: a resignation, an exit in the first month (two
    for the quadri and level 1) and one of an operaio pay the days employed.

    Args:
        clause: The clause of the CCNL, if it has one.
        period: The employment, with its end and its cause.
        last: Last employed day of the month.
        level_code: Level of the worker.
        category: Category of the worker, ``None`` when unknown.
        roles: Roles of the worker, ``None`` when unknown.

    Returns:
        ``clause`` for an employment that ends on ``last``, unless its cause,
        its length or the worker leave it out; a fact not stated does not.
    """
    if clause is None or period is None or period.ended_on != last:
        return None
    if _holds(clause, category, roles) is False:
        return None
    causes = {None, TerminationCause.DISMISSAL}
    if clause.dismissal_only and period.ended_by not in causes:
        return None
    first = clause.first_months_by_level.get(level_code, clause.first_months)
    return clause if last >= months_after(period.started_on, first) else None


def _missing(
    clause: ProbationExitPay,
    period: EmploymentPeriod,
    category: WorkerCategory | None,
    roles: frozenset[str] | None,
) -> str | None:
    """Return the first fact the clause needs that is not stated.

    Returns:
        A key of the inputs, ``None`` when every one is stated.
    """
    if period.probation_until is None:
        return "probation_until"
    if _holds(clause, category, roles) is None:
        return "category" if category is None else "roles"
    if clause.dismissal_only and period.ended_by is None:
        return "ended_by"
    return None


def paid_until(
    clause: ProbationExitPay | None,
    period: EmploymentPeriod | None,
    last: date,
    category: WorkerCategory | None = None,
    roles: frozenset[str] | None = None,
) -> date | None:
    """Return the day the pay of the month runs to, past the last day.

    Args:
        clause: The clause of the CCNL (:func:`owed_clause`), if it has one.
        period: The employment, with its end and its probation.
        last: Last employed day of the month.
        category: Category of the worker, ``None`` when unknown.
        roles: Roles of the worker, ``None`` when unknown.

    Returns:
        The last day when ``whole_month`` is set; otherwise the 15th for
        an end by the 15th, the last day of the month after it;
        ``None`` for an end outside the probation, a CCNL without the clause
        or a fact it needs that is not stated.
    """
    if clause is None or period is None or period.ended_on != last:
        return None
    if period.probation_until is None or last > period.probation_until:
        return None
    if _missing(clause, period, category, roles) is not None:
        return None
    return clause_pay_end(clause, last)


def clause_pay_end(clause: ProbationExitPay, last: date) -> date:
    """Find the pay end date if the probation clause applies.

    Returns:
        The 15th for a first-half exit, or the end of the month when the
        exit is later or the clause pays the whole month.
    """
    if not clause.whole_month and last.day <= _HALF:
        return last.replace(day=_HALF)
    return last.replace(day=calendar.monthrange(last.year, last.month)[1])


def first_day_after_maximum(
    clause: ProbationExitPay,
    hired: date,
    level: str,
    category: WorkerCategory | None = None,
    roles: frozenset[str] | None = None,
) -> date:
    """Return the first day past the ordinary maximum, before extensions.

    On a 1 March hire the 30th day is 30 March; a 31 March dismissal
    pays only through the actual exit, e.g. no employer month-end top-up.
    A three-month maximum from that hire ends on 31 May.

    Returns:
        The hire date advanced by the category days, the matching role's
        general months, the level days or finally the general months.
    """
    if category is not None and category in clause.longest_days_by_category:
        return hired + timedelta(days=clause.longest_days_by_category[category])
    if roles and not roles.isdisjoint(
        clause.longest_months_roles_by_level.get(level, ())
    ):
        return months_after(hired, clause.longest_months)
    days = clause.longest_days_by_level.get(level)
    if days is not None:
        return hired + timedelta(days=days)
    return months_after(hired, clause.longest_months)


def probation_unknown(
    clause: ProbationExitPay | None,
    period: EmploymentPeriod | None,
    last: date,
    category: WorkerCategory | None = None,
    roles: frozenset[str] | None = None,
    *,
    level: str = "",
) -> CalculationIssue | None:
    """Return the notice of an early exit with a fact of the clause not stated.

    Returns:
        A notice for an employment that ends on ``last`` within its
        probation, or within the longest one of the CCNL when it is not
        stated, and that misses a fact; else ``None``.
    """
    if clause is None or period is None or period.ended_on != last:
        return None
    until = period.probation_until
    if until is None and last >= first_day_after_maximum(
        clause, period.started_on, level, category, roles
    ):
        if (
            level not in clause.longest_months_roles_by_level
            or category in clause.longest_days_by_category
            or last >= months_after(period.started_on, clause.longest_months)
        ):
            return None
        return CalculationIssue(
            code="probation_duties_unknown",
            capability="base_salary",
            message=(
                "the shorter probation limit is used because longer-limit duties "
                "are not stated; certify the duties and actual probation end"
            ),
            status=CalculationStatus.PROVISIONAL,
            fact="roles",
            blocks=False,
        )
    if until is not None and last > until:
        return None
    fact = _missing(clause, period, category, roles)
    if fact is None:
        return None
    return CalculationIssue(
        code="probation_exit_unknown",
        capability="base_salary",
        message=(
            "the CCNL pays an employment ended during the probation to the half "
            "or to the end of the month: the run pays the days employed; state "
            f"{_INPUTS[fact]}"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=fact,
        blocks=False,
    )
