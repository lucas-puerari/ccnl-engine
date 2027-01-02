"""Append the premium to existing event postings without changing cash earnings."""

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.period.step.employer.services import run_employer_charges
from italian_payroll_engine.period.step.input.services import variable_events
from italian_payroll_engine.period.step.services import RunEvents, run_amounts
from italian_payroll_engine.run.types import PeriodId


@pytest.mark.parametrize("rate", [Decimal("9.5"), None])
def test_premium_uses_the_rounded_base_including_the_bonus(
    rate: Decimal | None,
) -> None:
    """DPR 1124/1965 art. 29: charge a known rate, or report its missing fact."""
    ctx = build_context(
        PeriodCalculationRequest(
            period_id=PeriodId(2026, 3),
            payment_date=date(2026, 3, 27),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            employer=EmployerProfile(headcount=Headcount(50), inail_rate=rate),
            opening_state=PeriodState.zero(),
            events=(BonusEvent(date(2026, 3, 10), Decimal(50)),),
        ),
        bundled_repository(),
        bundled_policies(),
    )
    events = RunEvents(*variable_events(ctx))
    final = run_employer_charges(ctx, events, run_amounts(ctx, events.totals))
    assert final.items[: len(events.items)] == events.items
    assert final.entries[: len(events.entries)] == events.entries
    # C3 June 2025 table plus EUR 50 bonus, rounded before multiplying by per mille.
    base = (Decimal("2158.26") + 50).quantize(Decimal(1), ROUND_HALF_UP)
    expected = (
        []
        if rate is None
        else [(base * rate / 1000).quantize(Decimal("0.01"), ROUND_HALF_UP)]
    )
    assert [
        entry.amount
        for entry in final.entries
        if entry.account is AccountKind.EMPLOYER_CONTRIBUTIONS
    ] == expected
    assert [item.amount for item in final.items[len(events.items) :]] == expected
    blockers = [i.blocks for i in final.totals.issues if i.code == "inail_rate_unknown"]
    assert blockers == ([True] if rate is None else [])
    decisions = [d for d in final.totals.decisions if d.capability == "inail"]
    if rate is not None:
        (premium,) = decisions
        assert Decimal(str(premium.inputs["base"])) == base
        assert premium.amount == expected[0]
