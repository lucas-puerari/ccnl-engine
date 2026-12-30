"""Apply a preferential tax regime to the pay item of one event."""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING, TypeGuard

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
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
from italian_payroll_engine.regime.nurse.rules import NURSE_OVERTIME
from italian_payroll_engine.regime.requirement.rules import (
    PRIVATE_NURSE_OVERTIME_UNKNOWN,
)
from italian_payroll_engine.working_time.event_kinds import OvertimeKind

if TYPE_CHECKING:
    from italian_payroll_engine.balance.cash.account.models import RegimeCapAccount
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.regime.models import PreferentialTaxRegime

_ZERO = Decimal(0)

_RegimeEvent = (
    BonusEvent | NightShiftEvent | HolidayWorkEvent | ShiftWorkEvent | OvertimeEvent
)
_WORK_TIME_EVENTS = (NightShiftEvent, HolidayWorkEvent, ShiftWorkEvent)


@dataclass(frozen=True, slots=True)
class RegimeOutcome:
    """Postings and records of a regime applied to one pay item.

    Attributes:
        intents: Substitute-tax posting, empty when nothing is eligible.
        ordinary_amount: Part of the pay item left to ordinary IRPEF.
        cap_used: Part of the annual cap this pay item consumed; zero for an
            uncapped regime.
        renewal_taxed: Renewal increment taxed at the substitute rate: the
            eligible amount of the uncapped regime.
        decision: The eligibility decision taken.
        issue: Provisional issue when the eligibility is unknown, or a
            non-blocking notice when a nursing declaration is unstated.
        nurse_overtime_gross: Gross cash overtime eligible for the nurse regime.
        nurse_overtime_taxed: Net overtime taxed at the nurse substitute rate.
    """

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
    """Return the regime covering ``event``, if any.

    A contract-renewal increment is covered when its accounting policy
    routes it to a substitute tax.  A night, holiday or shift supplement is
    covered by the work-time regime whatever the ordinary policy of the
    supplement kind, and draws on the work-time cap account. Only positive
    contractual cash overtime can enter the nurse regime.

    Returns:
        The coverage, or ``None`` when no regime covers the event.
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
    """Return the worker facts a regime is checked against.

    Every regime reads the same worker facts, declared once for the run:
    the prior-year employment income, the written waivers, the sector and
    the employer activity.  A renewal increment adds the signing date of
    its agreement.  Overtime also reads the worker's nursing eligibility.

    Returns:
        The facts of ``event``.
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
    """Assess the pay item of ``event`` and post its substitute tax.

    A capped regime only takes the substitute rate on the part of its annual
    cap not yet used this tax year; the excess is ordinary income.
    The nurse regime taxes overtime net of employee contributions.

    Args:
        event: The event being handled.
        kind: Pay item kind resolved for the event.
        substitute: Whether the accounting policy routes the kind to a
            substitute tax.
        ctx: Handler context carrying the regimes and the cap account.
        gross: Amount of the pay item.
        policy_id: Accounting policy of the pay item, cited by the posting.

    Returns:
        The outcome, or ``None`` when no regime covers the event.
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
    issue = None
    if assessment.reason_code == PRIVATE_NURSE_OVERTIME_UNKNOWN:
        issue = CalculationIssue(
            code="nurse_overtime_eligibility_unknown",
            status=CalculationStatus.PROVISIONAL,
            capability=decision.capability,
            cause=IssueCause.CONDITION,
            source=regime.source,
            blocks=False,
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
