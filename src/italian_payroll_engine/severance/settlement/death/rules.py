"""Conventional TFR quota for death beneficiaries with minimum service."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.intermittent.rules import yearly_payments
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.termination.death.rules import death_service_shortfall

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.termination.inputs import TerminationTFREvent


def death_supplement(
    ctx: RunContext, event: TerminationTFREvent, months: int | None
) -> tuple[Decimal, bool, int | None]:
    """Compute missing service months at the current monthly TFR quota.

    Returns:
        The extra TFR, whether the clause applies and its minimum in years.
        No wage was paid in the deemed months, so there is no IVS deduction.
    """
    work = ctx.contract.ccnl.work_rules
    notice = None if work is None else work.notice
    minimum = None if notice is None else notice.death_minimum_service_years
    period = ctx.request.employment_period
    if period is None or period.ended_by is not TerminationCause.DEATH:
        return Decimal(0), False, minimum
    contract = ctx.request.contract_type
    permanent = isinstance(contract, Permanent) or (
        isinstance(contract, Apprentice) and not contract.fixed_term
    )
    short = death_service_shortfall(
        minimum,
        period.started_on,
        event.event_date,
        permanent=permanent,
        probation_until=period.probation_until,
    )
    if not short or event.eligible_death_survivor is not True or months is None:
        return Decimal(0), short, minimum
    assert minimum is not None
    missing = max(0, minimum * 12 - months)
    monthly_quota = (
        ctx.tfr_pay
        * yearly_payments(ctx.contract.ccnl, event.event_date)
        / 12
        / ctx.contract.year_rules.tfr.accrual_divisor
    )
    return money(monthly_quota * missing), short, minimum
