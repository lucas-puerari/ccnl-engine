"""Handler of the availability allowance of an intermittent worker."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.facade import StandbyEarning
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _ZERO, _require_resolution
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.validity.rules import TimeSeries
    from italian_payroll_engine.working_time.availability.inputs import (
        IntermittentAvailabilityEvent,
    )
    from italian_payroll_engine.working_time.availability.models import (
        IntermittentAvailability,
    )

__all__ = ["AvailabilityTerms", "_handle_availability"]

_FEATURE = "standby"
_KIND = "availability_earning"
_MONTHS = Decimal(12)


@dataclass(frozen=True)
class AvailabilityTerms:
    """The CCNL rule a run pays the availability allowance with.

    Attributes:
        rule: The CCNL rule, ``None`` when the CCNL has none.
        ruleset: Ruleset identifier of the CCNL.
        version: Ruleset version.
        monthly_pay: Monthly normale retribuzione of the level: the minimum,
            the seniority and the cash allowances.
        months: Monthly payments a year of the CCNL, for the ratei.
    """

    rule: IntermittentAvailability | None
    ruleset: str
    version: str
    monthly_pay: Decimal
    months: TimeSeries | None


def _base(event: IntermittentAvailabilityEvent, terms: AvailabilityTerms) -> Decimal:
    """Return the monthly base: the pay, with the ratei when the CCNL says so.

    Returns:
        ``monthly_pay``, times the months of the year over 12 when the rule
        holds the ratei of the extra months.

    Raises:
        MissingRuleError: When the ratei are due and the CCNL states no
            number of monthly payments.
    """
    if not present(terms.rule).with_extra_months:
        return terms.monthly_pay
    if terms.months is None:
        msg = "the CCNL states no number of monthly payments for the ratei"
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    with rule_scope(ruleset=terms.ruleset, feature=_FEATURE):
        months = terms.months.value_at(event.event_date)
    return terms.monthly_pay * months / _MONTHS


def _handle_availability(
    event: IntermittentAvailabilityEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Pay the share of the month the worker was available.

    Returns:
        The allowance in cash, inside the INPS and IRPEF bases and outside
        the TFR (D.Lgs. 81/2015 art. 16: excluded from every institute).

    Raises:
        MissingRuleError: When the CCNL sets no availability allowance.
    """
    terms = ctx.availability
    if terms is None or terms.rule is None:
        msg = "the CCNL of the run sets no availability allowance"
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature=_FEATURE,
            ruleset=None if terms is None else terms.ruleset,
            remediation="pay the allowance as a bonus with the agreed amount",
        )
    rule = terms.rule
    base = _base(event, terms)
    gross = money(rule.rate * base * event.month_share)
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.context)
    item = StandbyEarning(
        item_id=ctx.evt_id,
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        kind="availability_earning",
        quantity=event.month_share,
        amount=gross,
    )
    decision = CalculationDecision(
        capability=_FEATURE,
        status=CalculationStatus.FINAL,
        reason_code="ccnl_intermittent_availability_applied",
        rule=terms.ruleset,
        rule_version=terms.version,
        inputs={
            "rate": rule.rate,
            "monthly_pay": terms.monthly_pay,
            "base": money(base),
            "month_share": event.month_share,
        },
        source=rule.provenance.location,
        amount=gross,
    )
    return EventEffect(
        items=[item],
        intents=[
            PostingIntent(
                entry_id=f"cash_{ctx.evt_id}",
                source_item_id=ctx.evt_id,
                pay_item_kind=_KIND,
                account=AccountKind.CASH_EARNINGS,
                amount=gross,
                policy_decision_id=resolution.policy_id,
            )
        ],
        inps_delta=gross,
        irpef_delta=gross,
        tfr_delta=_ZERO,
        decisions=[decision],
    )
