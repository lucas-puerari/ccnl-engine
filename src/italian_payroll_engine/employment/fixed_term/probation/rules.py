"""The notice of a probation longer than a fixed-term contract allows."""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.sickness.window.rules import months_after

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["PROBATION_TOO_LONG", "longest_probation", "probation_length_issue"]

#: Notice of a stated probation past the part of the term the CCNL allows.
PROBATION_TOO_LONG = "fixed_term_probation_too_long"
_MONTH_DAYS = 30


def longest_probation(started_on: date, months: int, divisor: int) -> date:
    """Return the last day of the longest probation of a contract.

    Returns:
        The whole months of ``months`` over ``divisor`` from the hire, by the
        calendar, and the rest as days of a month of thirty, rounded up.
    """
    whole, rest = divmod(months, divisor)
    days = -(-rest * _MONTH_DAYS // divisor)
    return months_after(started_on, whole) + timedelta(days=days - 1)


def probation_length_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a stated probation longer than the CCNL allows.

    Returns:
        A notice that does not block on the runs of the months the probation
        lasts; ``None`` within the limit, for another contract, or when the
        end of the probation or the planned length is not stated.
    """
    rules, request = ctx.contract.ccnl.work_rules, ctx.request
    clause = None if rules is None else rules.fixed_term_probation
    contract, period = request.contract_type, request.employment_period
    if clause is None or period is None or not isinstance(contract, FixedTerm):
        return None
    until, months = period.probation_until, contract.planned_months
    month = date(request.period_id.year, request.period_id.month, 1)
    if until is None or months is None or until < month:
        return None
    last = longest_probation(period.started_on, months, clause.divisor)
    if until <= last:
        return None
    return CalculationIssue(
        code=PROBATION_TOO_LONG,
        capability="base_salary",
        message=(
            f"the probation stated to {until} is longer than the CCNL allows "
            f"for a term of {months} months, which ends it on {last}; the run "
            "reads the date stated. The law sets a shorter limit of its own "
            "(D.Lgs. 104/2022 art. 7 c. 2), which the run does not check"
        ),
        status=CalculationStatus.PROVISIONAL,
        source=clause.provenance.location,
        cause=IssueCause.CONDITION,
        blocks=False,
    )
