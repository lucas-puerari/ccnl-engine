"""Settle fixed pay of past months via the existing arrears tax handler."""

from __future__ import annotations

from calendar import monthrange
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.element.rules import (
    _allowance_active,
    allowance_in_month,
)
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
    from italian_payroll_engine.compensation.models import Allowance, Level
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.seniority.inputs import SeniorityFact

_ZERO = Decimal(0)


@dataclass(frozen=True)
class ReinstatementTerms:
    """The contract and level whose monthly fixed pay is to be restored.

    Attributes:
        ccnl: The CCNL of the run.
        level: The level of the worker, its individual elements among the
            allowances.
        part_time_ratio: Share of the full time the worker is paid at.
        roles: Roles of the worker, those held before the dismissal.
        seniority: Service of the worker, for the allowances gated by months.
        level_started_on: Start of the service in the level, for the same.
        category: Category of the worker.
        priced_on: Day the individual elements were set off against the
            allowances they absorb; ``None`` without such a day.
    """

    ccnl: CCNL
    level: Level
    part_time_ratio: Decimal = Decimal(1)
    roles: frozenset[str] = frozenset()
    seniority: SeniorityFact | None = None
    level_started_on: date | None = None
    category: WorkerCategory | None = None
    priced_on: date | None = None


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


def _restored(allowance: Allowance, terms: ReinstatementTerms, first: date) -> bool:
    """Return whether the worker would have been paid the allowance in a month.

    Returns:
        ``True`` for an individual element when the CCNL restores them, and for
        an allowance the clause restores, in force in the month for the roles
        and the service of the worker.
    """
    if allowance.individual:
        return terms.ccnl.reinstatement_individual_pay
    service = terms.seniority
    return allowance.reinstatement_relevant and _allowance_active(
        allowance,
        terms.roles,
        None if service is None else service.service_months_on(first),
        first,
        None if service is None else service.career_months_at(first),
        terms.level_started_on,
        terms.category,
    )


def _month_amount(
    allowance: Allowance, terms: ReinstatementTerms, first: date
) -> Decimal | None:
    """Return the full-time amount of an allowance in a past month.

    The run sets the individual elements off against the tranche in force on
    its own day only: an earlier tranche is set off here.

    Returns:
        The amount, net of the elements that absorb it; ``None`` without a table.
    """
    period = allowance.monthly.period_at(first)
    if period is None or period.value is None:
        return None
    day = terms.priced_on
    if day is None or period == allowance.monthly.period_at(day):
        return period.value
    absorbed = sum(
        (
            other.monthly.value_at(first)
            for other in terms.level.fixed_allowances
            if other.individual and other.code in allowance.absorbing_codes
        ),
        _ZERO,
    )
    return max(_ZERO, period.value - absorbed)


def _restored_lines(
    terms: ReinstatementTerms, first: date, *, thirteenth: bool = False
) -> list[tuple[Decimal | None, bool]]:
    """Return the restored allowances of a month at the hours of the worker.

    Returns:
        Each amount, ``None`` without a table, and whether it enters the TFR
        base.
    """
    lines: list[tuple[Decimal | None, bool]] = []
    for allowance in terms.level.fixed_allowances:
        if not _restored(allowance, terms, first):
            continue
        value = _month_amount(allowance, terms, first)
        if value is not None and allowance.part_time_proportionable:
            value *= terms.part_time_ratio
        as_of = allowance_in_month(allowance, first, terms.roles, terms.category)
        if thirteenth and (as_of.months_per_year or 13) < 13:
            continue
        lines.append((value, as_of.tfr_relevant))
    return lines


def _tfr_share(terms: ReinstatementTerms, first: date) -> Decimal:
    """Return the share of a restored month that enters the TFR base.

    Returns:
        One when every allowance restored counts for the TFR.
    """
    inside = terms.level.base_salary.value_at(first) * terms.part_time_ratio
    total = inside
    for value, counts in _restored_lines(terms, first):
        amount = value or _ZERO
        total += amount
        inside += amount if counts else _ZERO
    return inside / total if total else Decimal(1)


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
        fixed = period.value * terms.part_time_ratio
        for value, _ in _restored_lines(terms, first):
            if value is None:
                issues.append(
                    _notice(
                        ctx,
                        "reinstatement_table_unknown",
                        f"no fixed allowance table for {first:%Y-%m}",
                    )
                )
                continue
            fixed += value
        days = monthrange(first.year, first.month)[1]
        amount = fixed * Decimal(covered) / Decimal(days)
        rounded = money(cumulative + amount) - money(cumulative)
        cumulative += amount
        parts.append((first, rounded))
    return parts, issues


def _thirteenth_parts(
    event: ReinstatementBackpayEvent,
    terms: ReinstatementTerms,
    parts: list[tuple[date, Decimal]],
) -> dict[date, tuple[Decimal, Decimal]]:
    """Put each year's restored thirteenth on its last priced month.

    Use that month's eligible wage. Whole months earn 1/12 and partial
    months earn 1/365 per restored day; unpriced months do not accrue.

    Returns:
        By reference month, the rounded thirteenth and its TFR base.
    """
    if terms.ccnl.reinstatement_thirteenth is None:
        return {}
    covered_by_month = dict(_months(event.first_day, event.last_day))
    years: dict[int, tuple[date, int]] = {}
    for first, _ in parts:
        covered = covered_by_month[first]
        whole = covered == monthrange(first.year, first.month)[1]
        _, units = years.get(first.year, (first, 0))
        years[first.year] = (first, units + (365 if whole else 12 * covered))
    return {
        first: _thirteenth_amount(terms, first, Decimal(units) / (12 * 365))
        for first, units in years.values()
    }


def _thirteenth_amount(
    terms: ReinstatementTerms, first: date, fraction: Decimal
) -> tuple[Decimal, Decimal]:
    """Price the eligible portion of a month's restored fixed pay.

    Returns:
        Gross and TFR amounts at the restored fraction of the year.
    """
    inside = total = terms.level.base_salary.value_at(first) * terms.part_time_ratio
    for value, counts in _restored_lines(terms, first, thirteenth=True):
        amount = value or _ZERO
        total += amount
        inside += amount if counts else _ZERO
    return money(total * fraction), money(inside * fraction)


def _add_arrears(effect: EventEffect, part: EventEffect) -> None:
    """Add the existing arrears handler's accounting and tax effects.

    Returns:
        None; mutates the accumulated effect.
    """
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

    The TFR base takes of each month the share of the elements that count for it.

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
    extras = _thirteenth_parts(event, terms, parts)
    due = sum((amount for _, amount in parts), _ZERO) + sum(
        (amount for amount, _ in extras.values()), _ZERO
    )
    if event.already_paid > due:
        issues.append(
            _notice(ctx, "reinstatement_overpaid", "already_paid exceeds priced pay")
        )
    remaining = min(event.already_paid, due)
    effect = EventEffect(issues=issues)
    for first, monthly in parts:
        extra, extra_tfr = extras.get(first, (_ZERO, _ZERO))
        gross = monthly + extra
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
        tfr_share = (monthly * _tfr_share(terms, first) + extra_tfr) / gross
        part.tfr_delta = money(part.tfr_delta * tfr_share)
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
