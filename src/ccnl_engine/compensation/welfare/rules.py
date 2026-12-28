"""The notice of a yearly welfare credit.

The credit is made available in kind, not paid: the run names it to the
employer, in January or at the end of the year, and posts nothing.  The
benefits given are a :class:`~ccnl_engine.variable_pay.inputs.WelfareEvent` of
the caller.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import CalculationIssue, CalculationStatus, IssueCause
from ccnl_engine.employment.fixed_term.inputs import FixedTerm
from ccnl_engine.employment.full_time.rules import part_time_ratio
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.run.models import RunKind
from ccnl_engine.sickness.window.rules import months_after
from ccnl_engine.variable_pay.inputs import WelfareEvent

if TYPE_CHECKING:
    from ccnl_engine.compensation.welfare.models import WelfareCredit
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.requests import PeriodCalculationRequest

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
    if not clause.year_end:
        return period_id.month == _JANUARY
    ended = None if period is None else period.ended_on
    leaves = ended is not None and (ended.year, ended.month) == (
        period_id.year,
        period_id.month,
    )
    return period_id.month == _DECEMBER or (leaves and period_id.month >= _SEPTEMBER)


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
    end = period.ended_on or contract.term_ends_on
    if end is None and contract.planned_months is not None:
        end = months_after(period.started_on, contract.planned_months) - _DAY
    if clause.fixed_term_contract_duration:
        planned = contract.planned_months
        if planned is not None:
            return planned < clause.fixed_term_months
        served = months_after(period.started_on, clause.fixed_term_months) - _DAY
        return end is not None and end < served
    if clause.year_end:
        last = date(first.year, 12, 31)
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
    late = period is not None and period.started_on > first and not clause.year_end
    still_on_trial = (
        period is not None
        and period.probation_until is not None
        and period.probation_until >= date(first.year, 12, 31)
    )
    if value is None or late or still_on_trial:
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
    return CalculationIssue(
        code=WELFARE_CREDIT_DUE,
        capability="welfare",
        message=(
            f"the CCNL has the employer make {value} euro of welfare "
            f"available for {first.year}, once the probation is over: it is no "
            "sum of the payslip and the run posts nothing; state the benefits "
            "given as WelfareEvent"
        ),
        status=CalculationStatus.FINAL,
        source=clause.provenance.location,
        cause=IssueCause.CONDITION,
        blocks=False,
    )
