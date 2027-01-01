"""Direct checks of the award when the employment ends before vesting."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.loyalty.early_exit import rules
from italian_payroll_engine.compensation.loyalty.early_exit.rules import (
    early_exit_award,
)
from italian_payroll_engine.compensation.loyalty.rules import LoyaltySettlement
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.period.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.loyalty.models import LoyaltyPremium
    from italian_payroll_engine.period.context.services import RunContext

_HIRED = date(2006, 4, 1)
_END = date(2026, 3, 31)
_MUTUAL = TerminationCause.MUTUAL_AGREEMENT
_DISMISSED = TerminationCause.DISMISSAL


@pytest.fixture
def context() -> RunContext:
    """Use a controlled monthly pay of 1000.005 with bundled pay policies.

    Returns:
        The regular context for March 2026.
    """
    ctx = build_context(_req(3), bundled_repository(), bundled_policies())
    ccnl = ctx.contract.ccnl.model_copy(update={"ruleset": None})
    return replace(
        ctx,
        contract=replace(ctx.contract, ccnl=ccnl),
        regular_chain=MonthlyPayChain(Decimal("1000.005"), Decimal(0), ()),
    )


@pytest.fixture
def clause() -> LoyaltyPremium:
    """Use the bundled early-exit schedule.

    Returns:
        The two-tier early award clause.
    """
    rule = load_ccnl("consorzi-agrari-assocap").parameters.loyalty_premium
    assert rule is not None
    return rule


@pytest.mark.parametrize(
    ("service", "ended", "cause", "just", "years", "months", "amount", "fact"),
    [
        (None, _END, _MUTUAL, None, 20, 2, "2000.02", None),
        (None, date(2026, 3, 30), _MUTUAL, None, 19, 0, "0", None),
        (date(2002, 4, 1), _END, _DISMISSED, False, 24, 3, "3000.03", None),
        (date(2001, 4, 1), _END, _MUTUAL, None, 25, 0, "0", None),
        (None, _END, _DISMISSED, True, 20, 0, "0", None),
        (None, _END, TerminationCause.RESIGNATION, True, 20, 0, "0", None),
        (None, _END, _DISMISSED, None, 20, 0, "0", "just_cause"),
        (None, _END, None, None, 20, 0, "0", "ended_by"),
        (None, date(2026, 2, 28), _MUTUAL, None, 0, 0, "0", None),
        (None, None, None, None, 0, 0, "0", None),
    ],
)
def test_early_exit(
    context: RunContext,
    clause: LoyaltyPremium,
    service: date | None,
    ended: date | None,
    cause: TerminationCause | None,
    *,
    just: bool | None,
    years: int,
    months: int,
    amount: str,
    fact: str | None,
) -> None:
    """Monthly pay rounds to 1000.01 before multiplying by two or three."""
    period = EmploymentPeriod(
        started_on=_HIRED if service is None else date(2000, 4, 1),
        ended_on=ended,
        ended_by=cause,
        just_cause=just,
        uninterrupted_service_started_on=service,
    )
    result = early_exit_award(context, clause, period)
    assert result.amount == Decimal(amount)
    if fact is not None:
        (issue,) = result.issues
        assert (issue.code, issue.fact) == (f"loyalty_{fact}_unknown", fact)
        assert (issue.status, issue.cause, issue.blocks) == (
            CalculationStatus.INCOMPLETE,
            IssueCause.FACT,
            True,
        )
        assert (result.items, result.entries, result.decisions) == ((), (), ())
    elif months == 0:
        assert result == LoyaltySettlement()
    else:
        (earning,) = result.items
        (decision,) = result.decisions
        assert earning.quantity == Decimal(months)
        assert not result.issues
        assert (decision.rule, decision.rule_version) == (
            "ccnl/metalmeccanico-federmeccanica:parameters.loyalty_premium",
            "2026",
        )
        assert decision.reason_code == "loyalty_early_exit"
        assert dict(decision.inputs) == {
            "whole_years": str(years),
            "months": str(months),
        }
        assert decision.amount == Decimal(amount)


def test_no_award_when_the_hourly_base_is_unavailable(
    context: RunContext, clause: LoyaltyPremium, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An unavailable full award must not produce either tier."""

    def no_amount(ctx: RunContext, used: LoyaltyPremium, as_of: date) -> None:
        """Record the valuation inputs without a rate."""
        assert ctx is context
        assert used is clause
        assert as_of == _END

    monkeypatch.setattr(rules, "_award_amount", no_amount)
    assert (
        early_exit_award(
            context, clause, EmploymentPeriod(_HIRED, _END, ended_by=_MUTUAL)
        )
        == LoyaltySettlement()
    )


def test_two_thirds_of_an_hourly_award_rounds(
    context: RunContext,
    clause: LoyaltyPremium,
) -> None:
    """Ten hours at 1000.01/1000 pay 10.00, whose two thirds pay 6.67."""
    hourly = clause.model_copy(
        update={"manual_hours": Decimal(10), "hourly_divisor": Decimal(1000)}
    )
    found = early_exit_award(
        context, hourly, EmploymentPeriod(_HIRED, _END, ended_by=_MUTUAL)
    )
    assert found.amount == Decimal("6.67")
