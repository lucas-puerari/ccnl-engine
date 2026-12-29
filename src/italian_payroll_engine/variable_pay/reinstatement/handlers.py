"""Settle fixed pay of past months via the existing arrears tax handler."""

from __future__ import annotations

from calendar import monthrange
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.handlers import _handle_arrears
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from italian_payroll_engine.variable_pay.reinstatement.inputs import (
    ReinstatementBackpayEvent,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.models import CCNL
    from italian_payroll_engine.compensation.models import Level

_ZERO = Decimal(0)


@dataclass(frozen=True)
class ReinstatementTerms:
    """The contract and level whose monthly fixed minimum is to be restored."""

    ccnl: CCNL
    level: Level
    part_time_ratio: Decimal = Decimal(1)


def _months(first: date, last: date) -> list[tuple[date, int]]:
    """Return each covered month and the number of its covered calendar days.

    Returns:
        Month start and days covered, including both endpoints.
    """
    result = []
    year, month = first.year, first.month
    while (year, month) <= (last.year, last.month):
        days = monthrange(year, month)[1]
        start = max(first, date(year, month, 1))
        end = min(last, date(year, month, days))
        result.append((date(year, month, 1), (end - start).days + 1))
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return result


def _notice(ctx: _EventHandlerCtx, code: str, message: str) -> CalculationIssue:
    """Mark an unknown historical amount without inventing wages.

    Returns:
        A provisional notice carrying the rule's source.
    """
    assert ctx.backpay is not None
    rule = ctx.backpay.ccnl.reinstatement_backpay
    assert rule is not None
    assert rule.location is not None
    return CalculationIssue(
        code=code,
        capability="contract_renewal_arrears",
        message=f"{rule.location.section}: {message}",
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
        source=rule.location,
    )


def _priced_parts(
    event: ReinstatementBackpayEvent, ctx: _EventHandlerCtx, terms: ReinstatementTerms
) -> tuple[list[tuple[date, Decimal]], list[CalculationIssue]]:
    """Find table pay for covered days, omitting unpriced historical months.

    Returns:
        Month amounts and notices for unpriced months.
    """
    parts: list[tuple[date, Decimal]] = []
    issues: list[CalculationIssue] = []
    cumulative = _ZERO
    for first, covered in _months(event.first_day, event.last_day):
        period = terms.level.base_salary.period_at(first)
        if period is None or period.value is None:
            issues.append(
                _notice(
                    ctx,
                    "reinstatement_table_unknown",
                    f"no salary table for {first:%Y-%m}; this month is not priced",
                )
            )
            continue
        fixed = period.value
        for allowance in terms.level.fixed_allowances:
            if allowance.reinstatement_relevant and allowance.role is None:
                allowance_period = allowance.monthly.period_at(first)
                if allowance_period is None or allowance_period.value is None:
                    issues.append(
                        _notice(
                            ctx,
                            "reinstatement_table_unknown",
                            f"no fixed allowance table for {first:%Y-%m}",
                        )
                    )
                    continue
                fixed += allowance_period.value
        days = monthrange(first.year, first.month)[1]
        amount = fixed * terms.part_time_ratio * Decimal(covered) / Decimal(days)
        rounded = money(cumulative + amount) - money(cumulative)
        cumulative += amount
        parts.append((first, rounded))
    return parts, issues


def _add_arrears(effect: EventEffect, part: EventEffect) -> None:
    """Add the existing arrears handler's accounting and tax effects."""
    effect.items.extend(part.items)
    effect.intents.extend(part.intents)
    effect.inps_delta += part.inps_delta
    effect.tfr_delta += part.tfr_delta
    effect.irpef_delta += part.irpef_delta
    effect.apart_inps_delta += part.apart_inps_delta
    effect.apart_arrears += part.apart_arrears
    effect.decisions.extend(part.decisions)
    effect.issues.extend(part.issues)


def _handle_reinstatement(
    event: ReinstatementBackpayEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Price known months only, less earlier payments, using arrears taxation.

    Returns:
        Arrears effects and notices for months that could not be priced.

    Raises:
        InvalidInputError: When the span extends beyond the payment month.
    """
    if (event.last_day.year, event.last_day.month) > (
        ctx.payment_date.year,
        ctx.payment_date.month,
    ):
        msg = "last_day is after the payment month"
        raise InvalidInputError(msg, field="last_day")
    terms = ctx.backpay
    if (
        terms is None
        or terms.ccnl.reinstatement_backpay is None
        or terms.ccnl.reinstatement_backpay.location is None
    ):
        return EventEffect(
            issues=[
                CalculationIssue(
                    code="reinstatement_rule_unknown",
                    capability="contract_renewal_arrears",
                    message=(
                        "No reinstatement backpay rule is recorded for this contract"
                    ),
                    status=CalculationStatus.PROVISIONAL,
                    cause=IssueCause.RULE,
                    blocks=False,
                )
            ]
        )
    if event.already_paid is None:
        return EventEffect(
            issues=[
                _notice(
                    ctx,
                    "reinstatement_paid_unknown",
                    "state already_paid for the span before backpay can be settled",
                )
            ]
        )
    if terms.ccnl.parameters.seniority_increments.maximum_count:
        return EventEffect(
            issues=[
                _notice(
                    ctx,
                    "reinstatement_seniority_unknown",
                    "historical seniority increments cannot be priced from "
                    "the fixed minimum alone",
                )
            ]
        )
    parts, issues = _priced_parts(event, ctx, terms)
    due = sum((amount for _, amount in parts), _ZERO)
    if event.already_paid > due:
        issues.append(
            _notice(ctx, "reinstatement_overpaid", "already_paid exceeds priced pay")
        )
    remaining = min(event.already_paid, due)
    effect = EventEffect(issues=issues)
    for first, gross in parts:
        paid = min(remaining, gross)
        remaining -= paid
        net = gross - paid
        if not net:
            continue
        arrears = ArrearsEvent(
            event_date=event.event_date,
            amount=net,
            reference_period=PeriodId(first.year, first.month),
            separate_tax_rate=event.separate_tax_rate,
            unused_deductions=(None if event.unused_deductions is None else _ZERO),
        )
        month_ctx = replace(ctx, evt_id=f"{ctx.evt_id}_{first:%Y%m}")
        part = _handle_arrears(arrears, month_ctx)
        if event.unused_deductions is not None:
            part.apart_arrears = tuple(
                replace(
                    a,
                    deduction_group=ctx.evt_id,
                    unused_deductions=event.unused_deductions,
                )
                for a in part.apart_arrears
            )
        _add_arrears(effect, part)
    return effect
