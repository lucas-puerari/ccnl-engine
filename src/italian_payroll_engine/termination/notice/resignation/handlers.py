"""Termination treatment on a resignation for just cause."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.employment.period.inputs import (
    DismissalGround,
    TerminationCause,
)
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _require_resolution
from italian_payroll_engine.pay_item.severance.models import ResignationIndemnityItem
from italian_payroll_engine.termination.notice.band.services import NOTICE, _issue

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
    from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
    from italian_payroll_engine.termination.notice.resignation.models import (
        JustCauseResignation,
    )
    from italian_payroll_engine.termination.notice.services import NoticeTerms

KIND = "resignation_indemnity_item"


def resignation_terms(
    event: NoticeIndemnityEvent, terms: NoticeTerms, cause: TerminationCause
) -> tuple[NoticeTerms, JustCauseResignation | None]:
    """Route the notice to the certified retirement or justified dismissal band.

    Conditions not stated are read as not met, the ordinary case of a worker
    who resigns for just cause (:func:`retirement_issues` says so).

    Returns:
        The terms, and the additional award of a worker who does not retire.
    """
    rule = None if terms.rules is None else terms.rules.just_cause_resignation
    if (
        rule is None
        or cause is not TerminationCause.RESIGNATION
        or not terms.just_cause
    ):
        return terms, None
    if event.retirement_conditions_met:
        return replace(terms, ground=DismissalGround.RETIREMENT), None
    return replace(terms, ground=DismissalGround.JUSTIFIED_REASON), rule


def retirement_issues(event: NoticeIndemnityEvent) -> tuple[CalculationIssue, ...]:
    """Say that the award supposes a worker without the retirement conditions.

    Returns:
        A notice that blocks nothing, or none when the conditions are stated.
    """
    if event.retirement_conditions_met is not None:
        return ()
    return (
        CalculationIssue(
            code="resignation_retirement_conditions_unknown",
            message="the award of a resignation for just cause supposes a worker who "
            "does not meet the conditions for a pension; if they are met, state "
            "NoticeIndemnityEvent.retirement_conditions_met: the notice of the "
            "retirement is due in its place",
            status=CalculationStatus.PROVISIONAL,
            capability=NOTICE,
            fact="retirement_conditions_met",
            blocks=False,
        ),
    )


def add_resignation_award(
    effect: EventEffect,
    rule: JustCauseResignation,
    terms: NoticeTerms,
    ended: date,
    ctx: _EventHandlerCtx,
) -> None:
    """Post the additional end-of-employment award apart from the notice.

    EUR 10,969.36 at a 23% TFR rate is EUR 2,522.95 separate tax before
    combining with the notice. The award adds zero to TFR and INPS bases.
    """
    if terms.hired_on is None:
        effect.issues.extend(
            _issue(
                "resignation_actual_service_unknown",
                "State the start of actual service.",
                fact="seniority",
            ).issues
        )
        return
    months = rule.months(terms.hired_on, ended)
    amount = money(terms.monthly * months)
    resolution = _require_resolution(ctx.resolver, KIND, ctx.context)
    item_id = f"{ctx.evt_id}_resignation"
    effect.items.append(
        ResignationIndemnityItem(
            item_id=item_id,
            competence_period=ctx.cp,
            payment_date=ctx.payment_date,
            quantity=Decimal(months),
            amount=amount,
        )
    )
    effect.intents.append(
        PostingIntent(
            entry_id=f"cash_{item_id}",
            source_item_id=item_id,
            pay_item_kind=KIND,
            account=AccountKind.CASH_EARNINGS,
            amount=amount,
            policy_decision_id=resolution.policy_id,
        )
    )
    effect.decisions.append(
        CalculationDecision(
            capability=NOTICE,
            status=CalculationStatus.FINAL,
            reason_code="resignation_indemnity_due",
            rule=f"{terms.rule}.just_cause_resignation",
            rule_version=terms.rule_version,
            source=rule.provenance.location,
            inputs={"months": str(months), "monthly_pay": terms.monthly},
            amount=amount,
        )
    )
