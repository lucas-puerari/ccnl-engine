"""The credit, the decision and the issue of the trattamento integrativo speciale."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.event.handlers import FringeThreshold, _EventHandlerCtx
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.ledger.remittance.models import SPECIAL_SUPPLEMENT_CREDIT
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.regime.models import EmployerActivity
from italian_payroll_engine.regime.requirement.rules import RegimeFacts
from italian_payroll_engine.working_time.inputs import NightShiftEvent
from italian_payroll_engine.working_time.tourism.services import (
    CAPABILITY,
    special_supplement_lines,
)
from tests.unit.italian_payroll_engine.event.builders import event_context

_DAY = date(2026, 3, 10)
_FACTS = RegimeFacts(
    prior_income=Decimal(30_000),
    activity=EmployerActivity.TOURISM,
    special_supplement=True,
)
_HOURS = NightShiftEvent(_DAY, hours=Decimal(6))
#: The night premium of the hours, with the hourly base it is a share of.
_RATE = CalculationDecision(
    capability="night_work",
    status=CalculationStatus.FINAL,
    reason_code="ccnl_supplement_applied",
    rule="r",
    rule_version="2026",
    inputs={"hourly_base_rate": Decimal(10)},
    amount=Decimal(15),
)


def _ctx(facts: RegimeFacts = _FACTS) -> _EventHandlerCtx:
    ctx = event_context(
        CompetencePeriod(year=2026, month=3),
        date(2026, 3, 27),
        bundled_policies(),
        PolicyContext(year=2026, as_of=_DAY),
        FringeThreshold(Decimal(1000), False, Decimal(2000), 2026, "fringe", "2026"),
    )
    return replace(ctx, evt_id="ev1", worker_facts=facts)


def test_the_supplement_is_posted_as_a_credit_outside_the_bases() -> None:
    """6 hours at 10 and the 15 of premium are 75: 15% is 11.25."""
    lines = special_supplement_lines(_HOURS, Decimal(15), (_RATE,), _ctx())

    (item,), (intent,), (decision,) = lines.items, lines.intents, lines.decisions
    assert (item.item_id, item.amount, item.quantity) == (
        "ev1_special_supplement",
        Decimal("11.25"),
        Decimal(1),
    )
    assert item.source == "L. 199/2025 art. 1 c. 18"
    assert (intent.entry_id, intent.source_item_id) == (
        "special_supplement_ev1",
        "ev1_special_supplement",
    )
    assert (intent.account, intent.amount) == (AccountKind.CREDITS, Decimal("11.25"))
    assert intent.remittance_code == SPECIAL_SUPPLEMENT_CREDIT
    assert (decision.capability, decision.reason_code) == (CAPABILITY, "paid")
    assert decision.amount == Decimal("11.25")
    assert dict(decision.inputs) == {"base": Decimal(75), "rate": Decimal("0.15")}
    assert lines.issues == []


def test_an_income_above_the_cap_is_decided_and_not_paid() -> None:
    """Above 40,000 of the year before."""
    facts = replace(_FACTS, prior_income=Decimal(40_001))

    lines = special_supplement_lines(_HOURS, Decimal(15), (_RATE,), _ctx(facts))

    (decision,) = lines.decisions
    assert decision.reason_code == "income_above_cap"
    assert decision.amount == Decimal(0)
    assert lines.items == []
    assert lines.intents == []


def test_a_worker_who_did_not_ask_has_no_line() -> None:
    """It is paid on request."""
    facts = replace(_FACTS, special_supplement=False)

    lines = special_supplement_lines(_HOURS, Decimal(15), (_RATE,), _ctx(facts))

    assert (lines.items, lines.intents, lines.decisions, lines.issues) == (
        [],
        [],
        [],
        [],
    )


@pytest.mark.parametrize(
    ("facts", "event", "code", "fact", "cause", "words"),
    [
        (
            replace(_FACTS, activity=None),
            _HOURS,
            "activity_unknown",
            "activity",
            IssueCause.FACT,
            "state EmployerProfile.activity",
        ),
        (
            replace(_FACTS, prior_income=None),
            _HOURS,
            "income_unknown",
            "employment_income",
            IssueCause.FACT,
            "state PriorYearTaxFacts.employment_income",
        ),
        (
            _FACTS,
            NightShiftEvent(_DAY, supplement_amount=Decimal(15)),
            "base_unknown",
            None,
            IssueCause.CONDITION,
            "state the hours of the event",
        ),
    ],
)
def test_a_missing_fact_blocks_with_its_own_code(
    facts: RegimeFacts,
    event: NightShiftEvent,
    code: str,
    fact: str | None,
    cause: IssueCause,
    words: str,
) -> None:
    """Nothing is paid until it is stated."""
    lines = special_supplement_lines(event, Decimal(15), (_RATE,), _ctx(facts))

    (issue,) = lines.issues
    assert issue.code == f"special_supplement_{code}"
    assert issue.capability == CAPABILITY
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.fact == fact
    assert issue.cause is cause
    assert words in issue.message
    assert lines.items == []
    assert lines.decisions == []
