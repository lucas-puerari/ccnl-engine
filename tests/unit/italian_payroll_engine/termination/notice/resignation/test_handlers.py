"""The award of a resignation for just cause and what it asks."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.severance.models import ResignationIndemnityItem
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.termination.notice.resignation.handlers import (
    add_resignation_award,
    retirement_issues,
)
from tests.unit.italian_payroll_engine.termination.notice.builders import (
    handler_context,
)
from tests.unit.italian_payroll_engine.termination.notice.test_worker import _terms

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx


def test_an_unknown_hire_names_the_seniority_and_pays_nothing() -> None:
    """The months of the award come from the actual service."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.notice is not None
    assert work.notice.just_cause_resignation is not None
    effect = EventEffect()

    add_resignation_award(
        effect,
        work.notice.just_cause_resignation,
        _terms(hired_on=None),
        date(2026, 3, 10),
        cast("_EventHandlerCtx", None),
    )

    assert [(i.code, i.fact) for i in effect.issues] == [
        ("resignation_actual_service_unknown", "seniority")
    ]
    assert [i.message for i in effect.issues] == ["State the start of actual service."]
    assert effect.items == []


def test_unstated_retirement_conditions_are_read_as_not_met() -> None:
    """The notice says what is supposed and which field changes it."""
    (issue,) = retirement_issues(NoticeIndemnityEvent(date(2026, 3, 10)))

    assert issue.message == (
        "the award of a resignation for just cause supposes a worker who "
        "does not meet the conditions for a pension; if they are met, state "
        "NoticeIndemnityEvent.retirement_conditions_met: the notice of the "
        "retirement is due in its place"
    )


def test_the_award_is_posted_apart_as_cash_with_its_decision() -> None:
    """Hired 2020, out on 10 March 2026: within ten years, four monthly pays.

    4 x 2,000 = 8,000, with the clause of the award as source.
    """
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.notice is not None
    rule = work.notice.just_cause_resignation
    assert rule is not None
    effect = EventEffect()

    add_resignation_award(
        effect,
        rule,
        _terms(hired_on=date(2020, 1, 1)),
        date(2026, 3, 10),
        handler_context(None),
    )

    item_id = "notice-1_resignation"
    assert effect.items == [
        ResignationIndemnityItem(
            item_id=item_id,
            competence_period=CompetencePeriod(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            quantity=Decimal(4),
            amount=Decimal(8000),
        )
    ]
    (intent,) = effect.intents
    assert intent.policy_decision_id
    assert intent == PostingIntent(
        entry_id=f"cash_{item_id}",
        source_item_id=item_id,
        pay_item_kind="resignation_indemnity_item",
        account=AccountKind.CASH_EARNINGS,
        amount=Decimal(8000),
        policy_decision_id=intent.policy_decision_id,
    )
    assert rule.provenance.location is not None
    assert effect.decisions == [
        CalculationDecision(
            capability="termination_notice",
            status=CalculationStatus.FINAL,
            reason_code="resignation_indemnity_due",
            rule="test.just_cause_resignation",
            rule_version="test",
            source=rule.provenance.location,
            inputs={"months": "4", "monthly_pay": Decimal(2000)},
            amount=Decimal(8000),
        )
    ]
    assert effect.issues == []
