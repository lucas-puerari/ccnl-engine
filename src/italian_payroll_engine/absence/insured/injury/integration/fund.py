"""Direct injury fund payments offset the employer's top-up, not INAIL."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
    from italian_payroll_engine.absence.insured.rules import MonthPay

_ZERO = Decimal(0)


class DirectFundOffset(BaseModel):
    """Dated daily and annual limits on a fund payment made outside payroll."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    effective_from: date
    daily_cap: Decimal = Field(gt=0)
    target_share: Decimal = Field(gt=0, le=1)
    annual_days: int = Field(gt=0)
    surgery_annual_days: int = Field(gt=0)
    provenance: RuleProvenance


def direct_fund_offset(
    rule: DirectFundOffset,
    event: WorkInjuryEvent | None,
    pay: MonthPay,
    indemnified_from: date,
    shares: dict[date, Decimal],
) -> Decimal:
    """Value confirmed fund days, without restarting the annual count each month.

    Returns:
        The amount to offset, or zero without confirmed eligible payments.
    """
    if event is None or event.direct_fund_payment not in {"ordinary", "surgery"}:
        return _ZERO
    limit = (
        rule.surgery_annual_days
        if event.direct_fund_payment == "surgery"
        else rule.annual_days
    )
    prior = event.direct_fund_days_by_year or {}
    # The fund uses a contractual day even when INAIL pays on a rest day.
    units = pay.quota.daily_hours or Decimal(1)
    daily = (pay.monthly + pay.agreed_share) * units / pay.quota.divisor
    total = _ZERO
    for day, insurer in shares.items():
        start = max(indemnified_from, rule.effective_from, date(day.year, 1, 1))
        if day < start or (day - start).days + prior.get(day.year, 0) >= limit:
            continue
        wage = daily + pay.piecework.get(day, _ZERO)
        total += min(rule.daily_cap, max(_ZERO, rule.target_share * wage - insurer))
    return total


def direct_fund_issues(
    rule: DirectFundOffset | None,
    event: WorkInjuryEvent,
    last: date,
    insured_days: int,
) -> tuple[CalculationIssue, ...]:
    """Name the missing decision without blocking the full employer top-up.

    Returns:
        A notice for an unstated decision on an applicable insured day.
    """
    if (
        rule is None
        or last < rule.effective_from
        or insured_days == 0
        or event.direct_fund_payment is not None
    ):
        return ()
    return (
        CalculationIssue(
            code="injury_direct_fund_unstated",
            message="State direct_fund_payment to offset the full employer top-up.",
            status=CalculationStatus.PROVISIONAL,
            capability="workplace_injury",
            cause=IssueCause.CONDITION,
            blocks=False,
        ),
    )
