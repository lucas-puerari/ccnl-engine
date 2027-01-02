"""Handler for contract-renewal arrears.

Art. 17 c. 1 lett. b TUIR (text in force until 31 December 2026; art. 19
c. 1 lett. b of the testo unico of D.Lgs. 117/2026 from 2027, see
:mod:`~italian_payroll_engine.irpef.separate.rules`) taxes
separately the "emolumenti arretrati per prestazioni di lavoro dipendente
riferibili ad anni precedenti, percepiti per effetto di leggi, di contratti
collettivi, [...] o per altre cause non dipendenti dalla volontà delle
parti"; art. 21 c. 1 sets the rate on half the income of the two years
before the year "in cui sono percepiti", which the caller supplies as
``separate_tax_rate``.  Arrears of the tax year of the run are not
"riferibili ad anni precedenti": they are ordinary employment income of
the year (art. 51 c. 1 TUIR) and enter the IRPEF base of the run.  The
year compared is the tax year of the run, so arrears paid by 12 January
with the December run of the year before belong to that year.

The separate tax waits for the contributions of the run, which reduce its
taxable (:mod:`~italian_payroll_engine.variable_pay.arrears.services`): the handler
leaves the arrears with their rate, and their decision to complete.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import ArrearsEvent
from italian_payroll_engine.event.handlers import (
    EventEffect,
    _EventHandlerCtx,
)
from italian_payroll_engine.irpef.separate.rules import separate_tax_rule
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.facade import ContractRenewalArrears
from italian_payroll_engine.pay_item.services import (
    _require_resolution,
    _treatment_from_resolution,
)
from italian_payroll_engine.variable_pay.arrears.models import ApartArrears

if TYPE_CHECKING:
    from italian_payroll_engine.run.types import PeriodId

_CAPABILITY = "contract_renewal_arrears"
_ZERO = Decimal(0)
#: Reason of arrears of an earlier tax year: separate taxation.
SEPARATE_TAXATION = "separate_taxation"
#: Reason of arrears of the tax year of the run: ordinary IRPEF.
ORDINARY_TAXATION = "ordinary_taxation"
#: Reason for a reconciliation of gross pay already paid in the tax year.
GROSS_PAY_RECOVERY = "gross_pay_recovery"
#: Reason of a sum paid once because of the termination (art. 17 c. 1 lett. a).
TERMINATION_AWARD = "termination_award"
#: Reason of arrears whose reference period is not stated.
REFERENCE_PERIOD_UNKNOWN = "reference_period_unknown"
#: Engine limitation of a rate the engine computes without the deductions of
#: art. 21 c. 4 TUIR the worker did not use in the years of the arrears.
UNUSED_DEDUCTIONS_UNKNOWN = "arrears_unused_deductions_unknown"
_RATE_UNKNOWN = "arrears_separate_rate_unknown"
AWARD_RATE_UNKNOWN = "termination_award_rate_unknown"
#: Issues of the facts only the separate tax needs.
RATE_FACTS_UNKNOWN = frozenset({
    UNUSED_DEDUCTIONS_UNKNOWN,
    _RATE_UNKNOWN,
    AWARD_RATE_UNKNOWN,
})


def _reason(reference: PeriodId | None, tax_year: int, index: str) -> str:
    """Return how the arrears of ``reference`` are taxed in ``tax_year``.

    Returns:
        One of the reasons of this module.

    Raises:
        InvalidInputError: When ``reference`` is after ``tax_year``: arrears
            cannot refer to a year not yet begun.
    """
    if reference is None:
        return REFERENCE_PERIOD_UNKNOWN
    if reference.year > tax_year:
        msg = (
            f"ArrearsEvent {index} refers to {reference.year}-"
            f"{reference.month:02d}, after the tax year {tax_year} of the run"
        )
        raise InvalidInputError(
            msg, field="ArrearsEvent.reference_period", feature=_CAPABILITY
        )
    return SEPARATE_TAXATION if reference.year < tax_year else ORDINARY_TAXATION


def _decision(
    reason: str, event: ArrearsEvent, tax_year: int, amount: Decimal | None = None
) -> CalculationDecision:
    reference = event.reference_period
    return CalculationDecision(
        capability=_CAPABILITY,
        status=(
            CalculationStatus.INCOMPLETE if amount is None else CalculationStatus.FINAL
        ),
        reason_code=reason,
        rule=(
            "ArrearsEvent.recover_overpayment"
            if reason == GROSS_PAY_RECOVERY
            else separate_tax_rule(tax_year).rule
        ),
        rule_version=str(tax_year),
        inputs={
            "tax_year": str(tax_year),
            "reference_period": (
                "unknown"
                if reference is None
                else f"{reference.year}-{reference.month:02d}"
            ),
            "amount": event.amount,
        },
        amount=amount,
    )


def _unknown_issue(index: str, tax_year: int) -> CalculationIssue:
    law = separate_tax_rule(tax_year)
    return CalculationIssue(
        code="arrears_reference_period_unknown",
        capability=_CAPABILITY,
        message=(
            f"ArrearsEvent {index} states no reference_period: arrears of an "
            f"earlier year are taxed separately ({law.citation}), "
            "those of the tax year of the run with the ordinary IRPEF; the "
            "run taxes them separately at the caller's rate as a simulation"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact="reference_period",
    )


def _rate_issue(index: str, tax_year: int) -> CalculationIssue:
    law = separate_tax_rule(tax_year)
    return CalculationIssue(
        code=_RATE_UNKNOWN,
        capability=_CAPABILITY,
        message=(
            f"ArrearsEvent {index}: the arrears are taxed separately at the "
            f"rate of half the income of the two years before ({law.rate_citation}); "
            "state ArrearsEvent.separate_tax_rate or "
            "PriorYearTaxFacts.net_income_biennio"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact="net_income_biennio",
    )


def _unused_issue(index: str) -> CalculationIssue:
    return CalculationIssue(
        code=UNUSED_DEDUCTIONS_UNKNOWN,
        capability=_CAPABILITY,
        message=(
            f"ArrearsEvent {index}: the separate tax is reduced by the deductions "
            "the worker did not use in the years of the arrears, which the "
            "worker declares (art. 21 c. 4 TUIR); state "
            "ArrearsEvent.unused_deductions, or "
            "PriorYearTaxFacts.arrears_unused_deductions for the una tantum"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact="unused_deductions",
        cause=IssueCause.FACT,
    )


def _termination_award(
    event: ArrearsEvent, ctx: _EventHandlerCtx, apart: ApartArrears
) -> EventEffect:
    """Return a sum paid once because of the termination, taxed apart.

    Returns:
        The sum in the INPS base, with the caller's rate if supplied.
        Otherwise the issue remains open until the run prices its TFR.
    """
    rate = event.separate_tax_rate
    issues = []
    if rate is None:
        issues.append(
            CalculationIssue(
                code=AWARD_RATE_UNKNOWN,
                capability=_CAPABILITY,
                message=(
                    f"ArrearsEvent {ctx.evt_id} is paid once because of the "
                    "termination (art. 17 c. 1 lett. a TUIR), taxed at the rate of "
                    "the TFR (art. 19 c. 2): state ArrearsEvent.separate_tax_rate"
                ),
                status=CalculationStatus.INCOMPLETE,
                cause=IssueCause.CONDITION,
            )
        )
    return EventEffect(
        inps_delta=event.amount,
        apart_inps_delta=event.amount,
        apart_arrears=(apart.at_rate(rate, "caller", final=True),),
        issues=issues,
    )


def _apart(
    event: ArrearsEvent, ctx: _EventHandlerCtx, apart: ApartArrears
) -> EventEffect:
    """Return arrears of an earlier tax year, or of an unstated one.

    Returns:
        The arrears in the INPS base, taxed apart at the caller's rate or at
        that of the biennio; the issues of the facts not stated.
    """
    unknown = apart.decision.reason_code == REFERENCE_PERIOD_UNKNOWN
    issues = [_unknown_issue(ctx.evt_id, ctx.tax_year)] if unknown else []
    computed, unused = event.separate_tax_rate is None, event.unused_deductions
    rate = ctx.worker_facts.arrears_rate if computed else event.separate_tax_rate
    if rate is None:
        issues.append(_rate_issue(ctx.evt_id, ctx.tax_year))
    elif unused is None:
        issues.append(_unused_issue(ctx.evt_id))
    source = "biennio" if computed else "caller"
    taxed = apart.at_rate(rate, source, unused, final=not unknown)
    return EventEffect(
        inps_delta=event.amount,
        apart_inps_delta=event.amount,
        apart_arrears=(taxed,),
        issues=issues,
    )


def _gross_recovery(event: ArrearsEvent, ctx: _EventHandlerCtx) -> Decimal:
    """Return the signed reversal for an earlier month in this tax year.

    Returns:
        The negative of the reconciled gross overpayment.

    Raises:
        InvalidInputError: When the reference is missing, outside the tax
            year or not earlier than the competence month, or the event
            claims separate taxation.
    """
    reference = event.reference_period
    separate = (
        event.on_termination
        or event.separate_tax_rate is not None
        or event.unused_deductions is not None
    )
    if (
        reference is None
        or reference.year != ctx.tax_year
        or (reference.year, reference.month) >= (ctx.cp.year, ctx.cp.month)
        or separate
    ):
        msg = (
            "gross recovery needs an earlier month in this tax year "
            "and ordinary taxation"
        )
        raise InvalidInputError(
            msg, field="ArrearsEvent.recover_overpayment", feature=_CAPABILITY
        )
    return -event.amount


def _handle_arrears(event: ArrearsEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Handle contract-renewal arrears.

    Arrears of an earlier tax year, or of an unstated one, are posted to
    CASH_EARNINGS and left to the separate tax; an unstated year also
    raises a ``missing_fact`` issue.
    Arrears of the tax year of the run are posted to CASH_EARNINGS and
    enter the IRPEF base of the run.  All enter its TFR base, except those of
    an item the CCNL leaves out of it (``ArrearsEvent.in_tfr_base``).
    An explicit same-year recovery reverses ordinary cash and bases.

    Returns:
        Handler result with the arrears item, its postings, the INPS and TFR
        bases it adds and its taxation decision.
    """
    tax_year = ctx.tax_year
    if event.recover_overpayment:
        gross, reason = _gross_recovery(event, ctx), GROSS_PAY_RECOVERY
    else:
        gross = event.amount
        reason = (
            TERMINATION_AWARD
            if event.on_termination
            else _reason(event.reference_period, tax_year, ctx.evt_id)
        )
    arrears_resolution = _require_resolution(ctx.resolver, _CAPABILITY, ctx.context)
    item = ContractRenewalArrears(
        item_id=ctx.evt_id,
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        quantity=Decimal(1),
        amount=gross,
    )
    intents = [
        PostingIntent(
            entry_id=f"cash_{ctx.evt_id}",
            source_item_id=ctx.evt_id,
            pay_item_kind=_CAPABILITY,
            account=AccountKind.CASH_EARNINGS,
            amount=gross,
            policy_decision_id=arrears_resolution.policy_id,
        )
    ]
    included = _treatment_from_resolution(arrears_resolution).tfr and event.in_tfr_base
    tfr = gross if included else _ZERO
    if reason in {ORDINARY_TAXATION, GROSS_PAY_RECOVERY}:
        return EventEffect(
            items=[item],
            intents=intents,
            inps_delta=gross,
            tfr_delta=tfr,
            irpef_delta=gross,
            decisions=[_decision(reason, event, tax_year, gross)],
        )
    apart = ApartArrears(
        item_id=ctx.evt_id,
        gross=gross,
        rate=None,
        unused_deductions=None,
        policy_id=arrears_resolution.policy_id,
        decision=_decision(reason, event, tax_year),
    )
    rule = _termination_award if reason == TERMINATION_AWARD else _apart
    effect = rule(event, ctx, apart)
    return replace(effect, items=[item], intents=intents, tfr_delta=tfr)
