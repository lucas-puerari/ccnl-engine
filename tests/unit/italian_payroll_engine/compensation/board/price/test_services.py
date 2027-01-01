"""The price of the board taken is due from net pay alone."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.board.price.handlers import BOARD_PRICE
from italian_payroll_engine.compensation.board.price.services import (
    board_due,
    withhold_board,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_DAY = date(2026, 1, 28)


@pytest.fixture
def ctx() -> RunContext:
    """Build the January context for a Turismo level-6 worker.

    Returns:
        The run context with bundled withholding policies.
    """
    request = PeriodCalculationRequest(
        ccnl_id="turismo-federalberghi",
        level_code="6",
        period_id=PeriodId(2026, 1),
        payment_date=_DAY,
        employer=EmployerProfile(headcount=Headcount(20)),
    )
    return build_context(request, bundled_repository(), bundled_policies())


def _decision(
    capability: str, reason: str, amount: Decimal | None
) -> CalculationDecision:
    return CalculationDecision(
        capability=capability,
        status=CalculationStatus.FINAL,
        reason_code=reason,
        rule="r",
        rule_version="1",
        amount=amount,
    )


@pytest.mark.parametrize(
    ("decisions", "expected"),
    [
        ((), Decimal(0)),
        (
            (
                _decision("board_price", BOARD_PRICE, Decimal("2.10")),
                _decision("board_price", BOARD_PRICE, None),
                _decision("board_price", "other", Decimal(5)),
                _decision("meal_indennity", BOARD_PRICE, Decimal(7)),
            ),
            Decimal("2.10"),
        ),
    ],
    ids=["no-decisions", "board-price-only"],
)
def test_only_the_board_decisions_are_due(
    decisions: tuple[CalculationDecision, ...], expected: Decimal
) -> None:
    """Another capability or reason, or no amount, adds nothing to the Decimal total."""
    due = board_due(decisions)
    assert isinstance(due, Decimal)
    assert due == expected


def test_nothing_due_posts_nothing(ctx: RunContext) -> None:
    """A zero amount: no line, no entry, no issue."""
    assert withhold_board(ctx, (), Decimal(0)) == ((), (), ())


def test_no_net_left_withholds_nothing_and_reports_all(ctx: RunContext) -> None:
    """A run with no net pay: no line, the whole price reported."""
    items, entries, issues = withhold_board(ctx, (), Decimal("4.20"))

    assert (items, entries) == ((), ())
    assert [i.code for i in issues] == ["board_price_residual"]
    assert "4.20" in issues[0].message


def test_board_due_with_net_available_posts_a_personal_withholding(
    ctx: RunContext,
) -> None:
    """Ten euros of net pay cover the full €4.20 board charge."""
    cash = LedgerEntry(
        entry_id="cash",
        competence_period=ctx.cp,
        payment_date=_DAY,
        pay_item_id="salary",
        pay_item_kind="salary",
        account=AccountKind.CASH_EARNINGS,
        amount=Decimal(10),
    )

    items, entries, issues = withhold_board(ctx, (cash,), Decimal("4.20"))

    assert not issues
    (item,) = items
    (entry,) = entries
    assert item.item_id == f"board_price_{ctx.run_id}"
    assert item.amount == entry.amount == Decimal("4.20")
    assert entry.pay_item_id == item.item_id
    assert entry.account is AccountKind.PERSONAL_WITHHOLDINGS
