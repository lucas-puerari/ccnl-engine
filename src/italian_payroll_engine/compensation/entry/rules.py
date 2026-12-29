"""The level, and the minimo, a hire on the entry pay of its CCNL is paid."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.ladder.rules import level_below
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.working_time.week.proportion.rules import scaled

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.entry.models import EntryPay
    from italian_payroll_engine.compensation.models import Level

__all__ = ["entry_level"]

_FIELD = "Permanent.entry_pay"


def entry_level(
    ccnl: CCNL,
    level: Level,
    chosen: bool,
    hired_on: date | None,
    as_of: date,
    clause: str | None = None,
    roles: frozenset[str] | None = None,
) -> Level:
    """Return the level the month of a permanent hire is paid at.

    A hire on the entry pay is paid the levels below of the period the
    months from the hire reach, never below the lowest level; past the last
    period, at the level.  A period with a percentage pays that share of the
    minimo, the other elements whole.  ``clause`` names one of two clauses.

    Returns:
        ``level`` itself without the entry pay or past its periods, else
        the lower level of the period, its minimo at the percentage of the
        period.

    Raises:
        InvalidInputError: When the entry pay is chosen on a CCNL without
            one or without the one named, at a level it excludes, without the
            hire date, or for a hire of the days the clause was suspended.
    """
    if not chosen:
        return level
    rule = None if ccnl.entry_pay is None else ccnl.entry_pay.named(clause)
    problem = _entry_pay_problem(ccnl, level, rule, clause, roles, hired_on)
    if problem is not None or rule is None or hired_on is None:
        raise InvalidInputError(str(problem), field=_FIELD, feature="base_salary")
    since = SeniorityFact.since(hired_on, SenioritySource.EMPLOYER_RECORDS)
    months = since.months_in_month(as_of.year, as_of.month)
    period = next(
        (
            p
            for p in rule.periods
            if p.months_from <= months
            and (p.months_until is None or months < p.months_until)
        ),
        None,
    )
    if period is None:
        return level
    paid = level_below(ccnl.levels, level, period.levels_below, clamp=True)
    if period.percentage is None:
        return paid
    share = scaled(paid.base_salary, period.percentage)
    return paid.model_copy(update={"base_salary": share})


def _entry_pay_problem(
    ccnl: CCNL,
    level: Level,
    rule: EntryPay | None,
    clause: str | None,
    roles: frozenset[str] | None,
    hired_on: date | None,
) -> str | None:
    """Return the first reason a hire cannot use the chosen entry-pay clause.

    Returns:
        The unchanged validation message, or ``None`` for an eligible hire.
    """
    problem = None
    if rule is None:
        named = "" if clause is None else f" clause {clause!r}"
        problem = f"{ccnl.meta.ccnl_id} has no entry pay{named}"
    elif level.code in rule.excluded_levels:
        problem = f"the entry pay of {ccnl.meta.ccnl_id} excludes level {level.code}"
    elif rule.required_role is not None and rule.required_role not in (roles or ()):
        problem = f"entry pay needs role {rule.required_role}"
    elif hired_on is None:
        problem = "the entry pay needs Employment.employment_period"
    elif rule.suspended_on(hired_on):
        problem = f"the entry pay of {ccnl.meta.ccnl_id} was suspended on {hired_on}"
    return problem
