"""Post ordinary wage support through the common INPS advance path."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.posting.services import post_lines
from italian_payroll_engine.absence.insured.support.inputs import FEATURE
from italian_payroll_engine.absence.insured.support.rules import support_pay
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.support.inputs import WageSupportEvent
    from italian_payroll_engine.event.handlers import _EventHandlerCtx


def handle_wage_support(event: WageSupportEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Advance the allowance and preserve the TFR base of the suspended hours.

    Returns:
        The insured advance and payroll deduction, or a missing-rule issue.

    Raises:
        InvalidInputError: When the date is not in the paid employment span.
    """
    terms = ctx.insured
    day = event.event_date
    if (
        terms is None
        or terms.employed is None
        or not terms.employed[0] <= day <= terms.employed[1]
    ):
        name = "WageSupportEvent.event_date"
        msg = f"{name} must be in the employed days of the monthly pay run"
        raise InvalidInputError(msg, field=name, feature=FEATURE)
    rules = None if terms.rules is None else terms.rules.wage_support
    limits = None if rules is None else rules.limits_at(day)
    if rules is None or limits is None:
        return EventEffect(
            issues=[
                CalculationIssue(
                    code="wage_support_limits_missing",
                    message=f"no wage-support rule or published ceiling on {day}",
                    status=CalculationStatus.INCOMPLETE,
                    capability=FEATURE,
                    cause=IssueCause.RULE,
                )
            ]
        )
    advance = support_pay(event, rules.rate, limits, terms.rates.wage_guarantee)
    effect = post_lines(
        (
            ("deduction", -money(event.deduction), "absence_deduction", event.hours),
            ("inps", advance, "maternity_item", event.hours),
        ),
        ctx,
        hours_in_month=True,
    )
    effect.tfr_delta = Decimal(0)
    effect.cover = DayCover.INSURER
    effect.decisions = [
        CalculationDecision(
            capability=FEATURE,
            status=CalculationStatus.FINAL,
            reason_code="ccnl_treatment_applied",
            rule=f"{terms.rule}.wage_support",
            rule_version=terms.rule_version,
            inputs={
                "hours": event.hours,
                "monthly_maximum": limits.maximum(event.reference_monthly_pay),
            },
            source=limits.provenance.location,
            amount=advance,
        )
    ]
    return effect
