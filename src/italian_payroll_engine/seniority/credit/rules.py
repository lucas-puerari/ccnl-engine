"""Credit past apprenticeship to seniority-increment thresholds only."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.employment.plan.rules import plan_months

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.seniority.models import SeniorityIncrements


def credited_increment_months(
    months: int | None,
    rules: SeniorityIncrements,
    request: PeriodCalculationRequest | None,
) -> int | None:
    """Return completed whole months for integer increment thresholds.

    The fractional credit is kept exact until compared to a whole-month
    threshold: floor(service + apprenticeship * share) gives the same
    threshold result without prescribing how the CCNL rounds the credit.
    Other benefits still use the uncredited service months.  The months a
    hire of a plan counts none for (``counted_after``) are taken off first.

    Returns:
        Months applicable to increments: the service months alone when the
        duration is unknown (a lower bound, reported as provisional), and
        ``None`` only without the ordinary seniority fact. Without a request,
        no apprenticeship or plan-based adjustment is applied.
    """
    if request is None:
        return months
    late = plan_months(rules.counted_after, request.roles)
    if months is not None and late is not None:
        months = max(months - late, 0)
    if (
        months is None
        or rules.apprenticeship_credit_share is None
        or isinstance(request.contract_type, Apprentice)
    ):
        return months
    duration = (
        None if request.seniority is None else request.seniority.apprenticeship_months
    )
    if duration is None:
        return months
    eligible = max(duration - rules.apprenticeship_credit_excluded_months, 0)
    total = Decimal(months) + Decimal(eligible) * rules.apprenticeship_credit_share
    return int(total // 1)
