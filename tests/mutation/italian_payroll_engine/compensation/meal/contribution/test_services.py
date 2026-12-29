"""Per-voucher worker contribution: bound, rounding and sign."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.compensation.meal.contribution.services import (
    contribution_due,
    contribution_issue,
)
from italian_payroll_engine.run.types import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _ctx(cost: str, standard: str, days: int) -> RunContext:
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
                            numerator=1, denominator=3
                        )
                    )
                )
            ),
            run_kind=RunKind.REGULAR,
            request=SimpleNamespace(
                meal_voucher_cost=Decimal(cost),
                standard_meal_cost=Decimal(standard),
                meal_voucher_count=days,
            ),
        ),
    )


def test_share_of_positive_excess_per_voucher() -> None:
    """EUR 7 excess costs EUR 2.33 per voucher, EUR 6.99 for three."""
    assert contribution_due(_ctx("11", "4", 3)) == Decimal("6.99")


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
