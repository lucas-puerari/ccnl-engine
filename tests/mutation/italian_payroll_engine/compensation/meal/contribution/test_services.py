"""Per-voucher worker contribution: bound, rounding and sign."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.compensation.meal.contribution import services
from italian_payroll_engine.compensation.meal.contribution.services import (
    contribution_decision,
    contribution_due,
    contribution_issue,
    withhold_meal_contribution,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.pay_item.selection.policies import CompetencePeriod
from italian_payroll_engine.pay_item.services import _make_entry
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.run.types import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


_DAY = date(2026, 6, 1)


def _ctx(
    cost: str | None, standard: str | None, days: int, numerator: int = 1
) -> RunContext:
    """Use a fraction stated in the rule, not an engine-derived expected amount.

    Returns:
        Minimal payable monthly context with a third-share rule.
    """
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=SimpleNamespace(
                    parameters=SimpleNamespace(
                        meal_employee_contribution=SimpleNamespace(
                            numerator=numerator,
                            denominator=3,
                            provenance=SimpleNamespace(location=None),
                        )
                    )
                ),
                tctx=SimpleNamespace(competence=_DAY),
            ),
            run_kind=RunKind.REGULAR,
            run_id="regular",
            cp=CompetencePeriod(year=2026, month=6),
            policy_context=PolicyContext(year=2026, as_of=_DAY),
            resolver=bundled_policies(),
            request=SimpleNamespace(
                payment_date=_DAY,
                meal_voucher_cost=None if cost is None else Decimal(cost),
                standard_meal_cost=None if standard is None else Decimal(standard),
                meal_voucher_count=days,
            ),
        ),
    )


def test_share_of_positive_excess_per_voucher() -> None:
    """Two thirds of EUR 7 round to EUR 4.67, then three cost EUR 14.01."""
    assert contribution_due(_ctx("11", "4", 3, numerator=2)) == Decimal("14.01")


def test_no_negative_contribution_below_standard() -> None:
    """EUR 4 cost beneath EUR 5 standard produces no worker debt."""
    assert contribution_due(_ctx("4", "5", 3)) == Decimal(0)


def test_other_contract_has_no_worker_contribution() -> None:
    """The rule is off when another contract has no worker-share clause."""
    ctx = _ctx("10", "4", 3)
    params = cast("SimpleNamespace", ctx.contract.ccnl.parameters)
    params.meal_employee_contribution = None
    assert contribution_due(ctx) == Decimal(0)
    assert contribution_issue(ctx) is None


def test_zero_count_produces_zero() -> None:
    """Even a EUR 6 excess is free of a contribution without vouchers."""
    assert contribution_due(_ctx("10", "4", 0)) == Decimal(0)
    assert contribution_issue(_ctx(None, "4", 0)) is None


@pytest.mark.parametrize(
    ("cost", "standard", "field"),
    [(None, "4", "meal_voucher_cost"), ("9", None, "standard_meal_cost")],
)
def test_a_missing_cost_blocks_the_calculation_of_the_share(
    cost: str | None, standard: str | None, field: str
) -> None:
    """Three vouchers without either price incur no assumed deduction."""
    ctx = _ctx(cost, standard, 3)
    assert contribution_due(ctx) == 0
    issue = contribution_issue(ctx)
    assert issue is not None
    assert (issue.fact, issue.status) == (field, CalculationStatus.INCOMPLETE)


def test_the_decision_excludes_other_entries_and_uses_the_capped_amount() -> None:
    """EUR 6.99 due; EUR 5 net can be withheld, leaving EUR 1.99 unpaid."""
    ctx = _ctx("11", "4", 3)
    cash = _make_entry(
        "base",
        "base",
        "base_salary_earning",
        ctx.cp,
        _DAY,
        AccountKind.CASH_EARNINGS,
        Decimal(5),
    )
    assert contribution_decision(ctx, (cash,)) == ()
    items, entries, issues = withhold_meal_contribution(
        ctx, (cash,), contribution_due(ctx)
    )
    (item,) = items
    (entry,) = entries
    (issue,) = issues
    (decision,) = contribution_decision(ctx, (cash, entry))
    assert (item.amount, entry.amount, decision.amount) == (Decimal(5),) * 3
    assert (entry.account, issue.code) == (
        AccountKind.PERSONAL_WITHHOLDINGS,
        "meal_contribution_uncovered",
    )
    assert decision.inputs == {"voucher_cost": "11", "standard_cost": "4", "days": "3"}


def test_the_facts_of_the_issue_and_of_the_decision() -> None:
    """A third of 11 - 4 is 2.33 a voucher, 6.99 for three, all withheld."""
    missing = contribution_issue(_ctx(None, "4", 3))
    assert missing is not None
    assert (missing.code, missing.capability) == (
        "meal_contribution_fact_unknown",
        "personal_withholdings",
    )
    ctx = _ctx("11", "4", 3)
    parameters = cast("SimpleNamespace", ctx.contract.ccnl.parameters)
    location = SimpleNamespace(section="art. 1")
    cash = _make_entry(
        "base",
        "base",
        "base_salary_earning",
        ctx.cp,
        _DAY,
        AccountKind.CASH_EARNINGS,
        Decimal(100),
    )
    _, (entry,), _ = withhold_meal_contribution(ctx, (cash,), contribution_due(ctx))
    parameters.meal_employee_contribution.provenance.location = location
    with pytest.MonkeyPatch.context() as patch:
        decision_type = Mock()
        patch.setattr(services, "CalculationDecision", decision_type)
        contribution_decision(ctx, (cash, entry))
    facts = decision_type.call_args.kwargs
    assert facts["source"] is location
    assert (
        facts["capability"],
        facts["status"],
        facts["rule"],
        facts["rule_version"],
        facts["amount"],
    ) == (
        "personal_withholdings",
        CalculationStatus.FINAL,
        "parameters.meal_employee_contribution",
        "2026",
        Decimal("6.99"),
    )


def test_both_costs_stated_leave_nothing_to_ask() -> None:
    """The share of EUR 11 over EUR 4 is computed, no fact missing."""
    assert contribution_issue(_ctx("11", "4", 3)) is None
