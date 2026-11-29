"""Handler for contract-renewal arrears.

Art. 17 c. 1 lett. b TUIR (text in force until 31 December 2026; art. 19
c. 1 lett. b of the testo unico of D.Lgs. 117/2026 from 2027, see
:mod:`~ccnl_engine.irpef.separate.rules`) taxes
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
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.event.facade import ArrearsEvent
from ccnl_engine.event.handlers import (
    EventEffect,
    _EventHandlerCtx,
)
from ccnl_engine.irpef.separate.rules import separate_tax_rule
from ccnl_engine.ledger.models import AccountKind, PostingIntent
from ccnl_engine.ledger.remittance.models import ARREARS_WITHHOLDING
from ccnl_engine.pay_item.facade import ContractRenewalArrears
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.pay_item.services import _require_resolution

if TYPE_CHECKING:
    from ccnl_engine.run.types import PeriodId

_CAPABILITY = "contract_renewal_arrears"
#: Reason of arrears of an earlier tax year: separate taxation.
SEPARATE_TAXATION = "separate_taxation"
#: Reason of arrears of the tax year of the run: ordinary IRPEF.
ORDINARY_TAXATION = "ordinary_taxation"
#: Reason of a sum paid once because of the termination (art. 17 c. 1 lett. a).
TERMINATION_AWARD = "termination_award"
#: Reason of arrears whose reference period is not stated.
REFERENCE_PERIOD_UNKNOWN = "reference_period_unknown"
#: Engine limitation of a rate the engine computes without the deductions of
#: art. 21 c. 4 TUIR the worker did not use in the years of the arrears.
UNUSED_DEDUCTIONS_UNKNOWN = "arrears_unused_deductions_unknown"
_NO_DEDUCTION = Decimal(0)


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
    reason: str, event: ArrearsEvent, tax_year: int, amount: Decimal | None
) -> CalculationDecision:
    reference = event.reference_period
    unknown = amount is None or reason == REFERENCE_PERIOD_UNKNOWN
    return CalculationDecision(
        capability=_CAPABILITY,
        status=CalculationStatus.INCOMPLETE if unknown else CalculationStatus.FINAL,
        reason_code=reason,
        rule=separate_tax_rule(tax_year).rule,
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
        code="arrears_separate_rate_unknown",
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
    event: ArrearsEvent,
    ctx: _EventHandlerCtx,
    item: ContractRenewalArrears,
    intents: list[PostingIntent],
) -> EventEffect:
    """Return a sum paid once because of the termination, taxed apart.

    Returns:
        The sum in the INPS and TFR bases, taxed at the caller's rate of the
        TFR; without the rate, an incomplete decision and issue.
    """
    rate, gross, tax_year = event.separate_tax_rate, event.amount, ctx.tax_year
    if rate is None:
        issue = CalculationIssue(
            code="termination_award_rate_unknown",
            capability=_CAPABILITY,
            message=(
                f"ArrearsEvent {ctx.evt_id} is paid once because of the "
                "termination (art. 17 c. 1 lett. a TUIR), taxed at the rate of "
                "the TFR (art. 19 c. 2): state ArrearsEvent.separate_tax_rate"
            ),
            status=CalculationStatus.INCOMPLETE,
            cause=IssueCause.CONDITION,
        )
        return EventEffect(
            items=[item],
            intents=intents,
            inps_delta=gross,
            tfr_delta=gross,
            decisions=[_decision(TERMINATION_AWARD, event, tax_year, None)],
            issues=[issue],
        )
    sep_tax = money(gross * rate)
    resolution = _require_resolution(ctx.resolver, _CAPABILITY, ctx.context)
    tax = PostingIntent(
        entry_id=f"sep_tax_{ctx.evt_id}",
        source_item_id=ctx.evt_id,
        pay_item_kind=_CAPABILITY,
        account=AccountKind.SEPARATE_TAX,
        amount=sep_tax,
        policy_decision_id=resolution.policy_id,
        remittance_code=ARREARS_WITHHOLDING,
    )
    decision = _decision(TERMINATION_AWARD, event, tax_year, sep_tax)
    inputs = {**decision.inputs, "separate_tax_rate": rate, "rate_source": "caller"}
    return EventEffect(
        items=[item],
        intents=[*intents, tax],
        inps_delta=gross,
        tfr_delta=gross,
        decisions=[replace(decision, inputs=inputs)],
    )


def _handle_arrears(event: ArrearsEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Handle contract-renewal arrears.

    Arrears of an earlier tax year, or of an unstated one, are posted to
    CASH_EARNINGS and taxed separately at the caller's rate on
    SEPARATE_TAX; an unstated year also raises a ``missing_fact`` issue.
    Arrears of the tax year of the run are posted to CASH_EARNINGS and
    enter the IRPEF base of the run.

    Returns:
        Handler result with the arrears item, its postings, the INPS base
        it adds and its taxation decision.
    """
    gross = event.amount
    tax_year = ctx.tax_year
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
    if reason == TERMINATION_AWARD:
        return _termination_award(event, ctx, item, intents)
    if reason == ORDINARY_TAXATION:
        return EventEffect(
            items=[item],
            intents=intents,
            inps_delta=gross,
            irpef_delta=gross,
            decisions=[_decision(reason, event, tax_year, gross)],
        )
    rate = event.separate_tax_rate
    if rate is None:
        rate = ctx.worker_facts.arrears_rate
    unknown = reason == REFERENCE_PERIOD_UNKNOWN
    issues = [_unknown_issue(ctx.evt_id, tax_year)] if unknown else []
    if rate is None:
        return EventEffect(
            items=[item],
            intents=intents,
            inps_delta=gross,
            decisions=[_decision(reason, event, tax_year, None)],
            issues=[*issues, _rate_issue(ctx.evt_id, tax_year)],
        )
    unused = event.unused_deductions
    sep_tax = max(money(gross * rate) - (unused or _NO_DEDUCTION), _NO_DEDUCTION)
    intents.append(
        PostingIntent(
            entry_id=f"sep_tax_{ctx.evt_id}",
            source_item_id=ctx.evt_id,
            pay_item_kind=_CAPABILITY,
            account=AccountKind.SEPARATE_TAX,
            amount=sep_tax,
            policy_decision_id=arrears_resolution.policy_id,
            remittance_code=ARREARS_WITHHOLDING,
        )
    )
    decision = _decision(reason, event, tax_year, sep_tax)
    computed = event.separate_tax_rate is None
    inputs = {
        **decision.inputs,
        "separate_tax_rate": rate,
        "rate_source": "biennio" if computed else "caller",
        **({} if unused is None else {"unused_deductions": unused}),
    }
    return EventEffect(
        items=[item],
        intents=intents,
        inps_delta=gross,
        decisions=[replace(decision, inputs=inputs)],
        issues=[*issues, *([_unused_issue(ctx.evt_id)] if unused is None else [])],
    )
