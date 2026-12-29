"""The notice of a yearly welfare credit.

The credit is made available in kind, not paid: the run names it to the
employer, in January or at the end of the year, and posts nothing.  The
benefits given are a :class:`~italian_payroll_engine.variable_pay.inputs.WelfareEvent`
of
the caller.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.full_time.rules import part_time_ratio
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.sickness.window.rules import months_after
from italian_payroll_engine.variable_pay.inputs import WelfareEvent

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.welfare.models import WelfareCredit
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["WELFARE_CREDIT_DUE", "welfare_issue"]

#: Notice of the welfare credit of the year.
WELFARE_CREDIT_DUE = "welfare_credit_due"
_JANUARY = 1
_SEPTEMBER = 9
_DECEMBER = 12
_DAY = timedelta(days=1)


def _named_in(request: PeriodCalculationRequest, clause: WelfareCredit) -> bool:
    """Return whether the run of the month names the credit of the year.

    Returns:
        ``True`` in January; for a credit of the end of the year, in December
        and in the month a worker leaves in from September.
    """
    period_id, period = request.period_id, request.employment_period
    if clause.eligibility_month is not None:
        return period_id.month == clause.eligibility_month % 12 + 1
    if not clause.year_end:
        return period_id.month == _JANUARY
    ended = None if period is None else period.ended_on
    leaves = ended is not None and (ended.year, ended.month) == (
        period_id.year,
        period_id.month,
    )
    return period_id.month == _DECEMBER or (leaves and period_id.month >= _SEPTEMBER)


def _fixed_term_end(contract: FixedTerm, period: EmploymentPeriod) -> date | None:
    """Find the actual or planned last day of the fixed term.

    Returns:
        The last day when stated or inferable, otherwise ``None``.
    """
    end = period.ended_on or contract.term_ends_on
    if end is None and contract.planned_months is not None:
        end = months_after(period.started_on, contract.planned_months) - _DAY
    return end


def _too_short(
    request: PeriodCalculationRequest, clause: WelfareCredit, first: date
) -> bool:
    """Return whether a fixed term ends before the service the clause asks.

    Returns:
        ``True`` when the stated end, of the contract or of the employment,
        leaves the year less than the months of service; ``False`` for a
        permanent worker or a term whose end is not stated.
    """
    contract, period = request.contract_type, request.employment_period
    if not isinstance(contract, FixedTerm) or period is None:
        return False
    end = _fixed_term_end(contract, period)
    if clause.fixed_term_contract_duration:
        planned = contract.planned_months
        if planned is not None:
            return planned < clause.fixed_term_months
        served = months_after(period.started_on, clause.fixed_term_months) - _DAY
        return end is not None and end < served
    if clause.year_end or clause.eligibility_month is not None:
        last = (
            date(first.year, clause.eligibility_month, clause.eligibility_day or 1)
            if clause.eligibility_month is not None
            else date(first.year, 12, 31)
        )
        first, end = max(first, period.started_on), min(end or last, last)
    served = months_after(first, clause.fixed_term_months) - _DAY
    return end is not None and end < served


def _service_months(request: PeriodCalculationRequest) -> int:
    """Count qualifying months of employment in the year.

    Returns:
        The number of months with at least fifteen calendar days of service.
    """
    period = request.employment_period
    year = request.period_id.year
    if period is None:
        return 12
    months = 0
    for month in range(1, 13):
        start = date(year, month, 1)
        finish = months_after(start, 1) - _DAY
        first = max(start, period.started_on)
        last = min(finish, period.ended_on or finish)
        if (last - first).days + 1 >= 15:
            months += 1
    return months


def _check_day(clause: WelfareCredit, first: date) -> date:
    """Return the day of the year on which the clause looks at the worker.

    Returns:
        The day the clause names, else ``first``, 1 January.
    """
    if clause.eligibility_month is None:
        return first
    return date(first.year, clause.eligibility_month, clause.eligibility_day or 1)


def _eligible(
    clause: WelfareCredit, period: EmploymentPeriod | None, check: date
) -> bool:
    """Return whether the worker is in service on ``check``, past the probation.

    Returns:
        ``True`` without the employment period; a credit of the end of the
        year takes who was hired later too.
    """
    if period is None:
        return True
    # Without a day of its own the clause takes who passes the probation in the year.
    passed = check if clause.eligibility_month else date(check.year, _DECEMBER, 31)
    return not (
        (period.started_on > check and not clause.year_end)
        or (period.ended_on is not None and period.ended_on < check)
        or (period.probation_until is not None and period.probation_until >= passed)
    )


def welfare_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of the welfare credit owed for the year.

    Returns:
        A notice that does not block on the regular run that names it
        (:func:`_named_in`), for a worker in service on 1 January, or at any
        time for a credit of the end of the year; ``None`` on another run, for a
        worker hired later or on a too short fixed term, and when the welfare
        events of the run already reach the value.
    """
    request, clause = ctx.request, ctx.contract.ccnl.parameters.welfare_credit
    if clause is None or ctx.run_kind is not RunKind.REGULAR:
        return None
    if not _named_in(request, clause):
        return None
    first = date(request.period_id.year, 1, 1)
    period, credit = request.employment_period, clause.yearly.period_at(first)
    value = None if credit is None else credit.value
    check = _check_day(clause, first)
    if value is None or not _eligible(clause, period, check):
        return None
    if clause.service_months_proportional:
        value = value * Decimal(_service_months(request)) / Decimal(12)
    if clause.part_time_proportional:
        value *= part_time_ratio(request) or 1
    value = money(value)
    given = sum(
        (e.amount for e in request.events if isinstance(e, WelfareEvent)), Decimal(0)
    )
    if given >= value or _too_short(request, clause, first):
        return None
    leave_day = (
        check if clause.eligibility_month is not None else date(first.year, 12, 31)
    )
    leave_name = (
        "unpaid, unindemnified leave"
        if clause.eligibility_month is not None
        else "unpaid leave"
    )
    return CalculationIssue(
        code=WELFARE_CREDIT_DUE,
        capability="welfare",
        message=(
            f"the CCNL has the employer make {value} euro of welfare "
            f"available for {first.year}, once the probation is over: it is no "
            "sum of the payslip and the run posts nothing; state the benefits "
            "given as WelfareEvent"
            + (
                f"; only if not on {leave_name} on {leave_day}; "
                "if that past-day fact is not available, confirm eligibility "
                "outside this run"
                if clause.eligibility_month is not None or clause.unpaid_leave_check
                else ""
            )
        ),
        status=CalculationStatus.FINAL,
        source=clause.provenance.location,
        cause=IssueCause.CONDITION,
        blocks=False,
    )
