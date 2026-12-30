"""Apply a preferential tax regime to the pay item of one event."""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING, TypeGuard

from italian_payroll_engine.event.facade import (
    BonusEvent,
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    ShiftWorkEvent,
)
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.ledger.remittance.models import REGIME_CODES
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.regime.eligibility.rules import (
    RegimeEligibility,
    RegimeFacts,
    assess_regime,
)
from italian_payroll_engine.regime.models import EmploymentSector
from italian_payroll_engine.regime.nurse import NURSE_OVERTIME
from italian_payroll_engine.working_time.event_kinds import OvertimeKind

if TYPE_CHECKING:
    from italian_payroll_engine.balance.cash.account.models import RegimeCapAccount
    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.regime.models import PreferentialTaxRegime

_ZERO = Decimal(0)

_RegimeEvent = (
    BonusEvent | NightShiftEvent | HolidayWorkEvent | ShiftWorkEvent | OvertimeEvent
)
_WORK_TIME_EVENTS = (NightShiftEvent, HolidayWorkEvent, ShiftWorkEvent)


@dataclass(frozen=True, slots=True)
class RegimeOutcome:
    """The tax posting, ordinary base delta, decisions and regime counters."""

    intents: tuple[PostingIntent, ...]
    ordinary_amount: Decimal
    cap_used: Decimal
    renewal_taxed: Decimal
    decision: CalculationDecision
    issue: CalculationIssue | None
    nurse_overtime_gross: Decimal = _ZERO
    nurse_overtime_taxed: Decimal = _ZERO


@dataclass(frozen=True, slots=True)
class _Coverage:
    """The regime covering an event and the cap account it draws on."""

    event: _RegimeEvent
    regime: PreferentialTaxRegime
    cap_account: RegimeCapAccount | None


def _paid_overtime(event: object, gross: Decimal) -> TypeGuard[OvertimeEvent]:
    """Filter out hours that are not cash overtime.

    Returns:
        Whether the event pays positive overtime outside the hours bank.
    """
    return (
        isinstance(event, OvertimeEvent)
        and gross > _ZERO
        and not event.banked
        and event.kind
        not in {
            OvertimeKind.SUPPLEMENTARY,
            OvertimeKind.SUPPLEMENTARY_NIGHT,
        }
    )


def _coverage(
    event: object, kind: str, substitute: bool, ctx: _EventHandlerCtx, gross: Decimal
) -> _Coverage | None:
    """Match an event to a substitute regime.

    Returns:
        The coverage for this event and pay item kind, or ``None``.
    """
    coverage: _Coverage | None = None
    if isinstance(event, BonusEvent) and substitute and ctx.rinnovo_regime is not None:
        coverage = _Coverage(event, ctx.rinnovo_regime, None)
    elif isinstance(event, _WORK_TIME_EVENTS) and ctx.work_time_regime is not None:
        coverage = _Coverage(event, ctx.work_time_regime, ctx.work_time_cap)
    elif ctx.nurse_overtime_regime is not None and _paid_overtime(event, gross):
        coverage = _Coverage(event, ctx.nurse_overtime_regime, None)
    if coverage is None or kind not in coverage.regime.eligible_kinds:
        return None
    return coverage


def regime_facts(event: _RegimeEvent, ctx: _EventHandlerCtx) -> RegimeFacts:
    """Collect worker and event facts.

    Returns:
        The worker facts, with the signing date for a renewal event.
    """
    signed_on = event.agreement_signed_on if isinstance(event, BonusEvent) else None
    return replace(ctx.worker_facts, agreement_signed_on=signed_on)


def apply_preferential_regime(
    event: object,
    kind: str,
    substitute: bool,
    ctx: _EventHandlerCtx,
    gross: Decimal,
    policy_id: str,
) -> RegimeOutcome | None:
    """Assess a pay item and post its substitute tax.

    Returns:
        The applied regime's outcome, or ``None`` for uncovered events.
    """
    coverage = _coverage(event, kind, substitute, ctx, gross)
    if coverage is None:
        return None
    regime, account = coverage.regime, coverage.cap_account
    if regime.regime_id == NURSE_OVERTIME:
        return _nurse_outcome(regime, ctx, gross, kind, policy_id)
    cap_available = None
    if account is not None and regime.annual_cap is not None:
        cap_available = account.available(regime.annual_cap)
    room, taxable_left = ctx.substitute_room, None
    if room is not None:
        taxable_left = room.renewal if account is None else room.work_time
    assessment = assess_regime(
        regime,
        regime_facts(coverage.event, ctx),
        gross,
        ctx.context.year,
        cap_available,
        taxable_left,
    )
    tax = money(assessment.eligible_amount * regime.flat_tax_rate)
    return RegimeOutcome(
        intents=_post_tax(ctx, regime, tax, kind, policy_id),
        ordinary_amount=assessment.ordinary_amount,
        cap_used=_ZERO if account is None else assessment.eligible_amount,
        renewal_taxed=assessment.eligible_amount if account is None else _ZERO,
        decision=assessment.decision(tax),
        issue=assessment.issue(),
    )


def _nurse_outcome(
    regime: PreferentialTaxRegime,
    ctx: _EventHandlerCtx,
    gross: Decimal,
    kind: str,
    policy_id: str,
) -> RegimeOutcome:
    """Assess overtime net of contributions, rounding on the run total.

    Returns:
        The eligibility outcome, and the tax only once contributions are known.
    """
    basis = ctx.nurse_overtime_basis
    before = basis.net(basis.before)
    net = basis.net(basis.before + gross) - before
    facts = ctx.worker_facts
    facts = replace(facts, sector=facts.sector or regime.required_sector)
    assessment = assess_regime(regime, facts, net, ctx.context.year)
    eligible = assessment.eligibility is RegimeEligibility.ELIGIBLE
    settled = eligible and basis.rate is not None
    taxed = net if settled else _ZERO
    tax = money((before + taxed) * regime.flat_tax_rate) - money(
        before * regime.flat_tax_rate
    )
    decision = assessment.decision(tax)
    codes = {"f24_code": REGIME_CODES[NURSE_OVERTIME]}
    if regime.required_sector is EmploymentSector.PUBLIC:
        codes["f24_ep_code"] = "176E"
    issue = assessment.issue()
    if issue is not None:
        issue = replace(
            issue,
            message=(
                "Ordinary tax used. Declare Employment.private_nurse_overtime: whether "
                "the worker is a nurse employed by an accredited private health or "
                "social-health facility."
            ),
        )
    return RegimeOutcome(
        intents=_post_tax(ctx, regime, tax, kind, policy_id),
        ordinary_amount=gross - taxed,
        cap_used=_ZERO,
        renewal_taxed=_ZERO,
        decision=replace(
            decision,
            inputs={
                **decision.inputs,
                "gross": gross,
                "employee_contributions": gross - net,
                **codes,
            },
        ),
        issue=issue,
        nurse_overtime_gross=gross if eligible else _ZERO,
        nurse_overtime_taxed=taxed,
    )


def _post_tax(
    ctx: _EventHandlerCtx,
    regime: PreferentialTaxRegime,
    tax: Decimal,
    kind: str,
    policy_id: str,
) -> tuple[PostingIntent, ...]:
    """Use the common substitute-tax account.

    Returns:
        The withholding posting for a positive tax, or an empty tuple.
    """
    if tax <= _ZERO:
        return ()
    return (
        PostingIntent(
            entry_id=f"{regime.regime_id}_tax_{ctx.evt_id}",
            source_item_id=ctx.evt_id,
            pay_item_kind=kind,
            account=AccountKind.SUBSTITUTE_TAX,
            amount=tax,
            policy_decision_id=policy_id,
            remittance_code=REGIME_CODES.get(regime.regime_id),
        ),
    )
