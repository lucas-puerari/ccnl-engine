"""Net deductions and their ledger provenance."""

from __future__ import annotations

from datetime import date
from decimal import Decimal, Inexact, localcontext
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.pay_item.selection.policies import CompetencePeriod
from italian_payroll_engine.personal_withholding.net.services import (
    NetDeduction,
    withhold_from_net,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_CP = CompetencePeriod(year=2026, month=7)
_DAY = date(2026, 7, 27)
_DEDUCTION = NetDeduction("board", "board", "board_residual", "board")


class _Resolver:
    def resolve(self, kind: str, context: object) -> SimpleNamespace:
        return SimpleNamespace(policy_id="withholding-policy")


def _ctx() -> RunContext:
    return cast(
        "RunContext",
        SimpleNamespace(
            run_id="run",
            cp=_CP,
            request=SimpleNamespace(payment_date=_DAY),
            resolver=_Resolver(),
            policy_context=object(),
        ),
    )


def _cash(amount: str) -> LedgerEntry:
    return LedgerEntry(
        entry_id="cash",
        competence_period=_CP,
        payment_date=_DAY,
        pay_item_id="salary",
        pay_item_kind="salary",
        account=AccountKind.CASH_EARNINGS,
        amount=Decimal(amount),
    )


def test_zero_due_does_not_calculate_net() -> None:
    """A zero deduction returns nothing without rounding unrelated ledger amounts."""
    with localcontext() as context:
        context.prec = 1
        context.traps[Inexact] = True
        assert withhold_from_net(_ctx(), (_cash("1.1"),), Decimal(0), _DEDUCTION) == (
            (),
            (),
            (),
        )


def test_withholding_line_has_one_unit() -> None:
    """The single deduction line represents one unit of the withheld amount."""
    items, _, _ = withhold_from_net(_ctx(), (_cash("10"),), Decimal(5), _DEDUCTION)
    assert items[0].quantity == Decimal(1)


def test_entry_records_the_resolved_policy() -> None:
    """A posted deduction retains the policy that authorized its treatment."""
    _, entries, _ = withhold_from_net(_ctx(), (_cash("10"),), Decimal(5), _DEDUCTION)
    assert entries[0].policy_decision_id == "withholding-policy"


def test_uncovered_amount_is_provisional() -> None:
    """A shortfall is reported provisionally when net pay cannot cover it."""
    _, _, issues = withhold_from_net(_ctx(), (), Decimal(5), _DEDUCTION)
    assert issues[0].status is CalculationStatus.PROVISIONAL
