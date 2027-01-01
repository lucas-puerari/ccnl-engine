"""Direct checks of period posting adjustments."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.posting.services import (
    _no_credits,
    _recovery_adjustment,
    post_run,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from tests.mutation.italian_payroll_engine.ledger.test_services import _amounts
from tests.mutation.italian_payroll_engine.sickness.test_handlers import _req


def test_non_agent_rejects_opening_tax_with_structured_feature() -> None:
    """An employer outside withholding cannot inherit withheld IRPEF."""
    opening = PeriodState.zero()
    tax = replace(opening.cash.tax, irpef=Decimal(1))
    opening = replace(opening, cash=replace(opening.cash, tax=tax))
    ctx = build_context(
        _req(3, opening=opening), bundled_repository(), bundled_policies()
    )
    with pytest.raises(InvalidInputError) as error:
        _no_credits(ctx)
    assert error.value.feature == "withholding_agent"


def test_post_run_records_delegated_union_dues_decision() -> None:
    """The stated delegation withholds ten euros and records its decision."""
    request = replace(
        _req(3, slug="gomma-plastica-federazione-gomma-plastica", level="F"),
        union_dues_amount=Decimal(10),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    result = post_run(ctx, _amounts(), ())
    assert tuple(
        d.amount for d in result.personal.decisions if d.capability == "union_dues"
    ) == (Decimal(10),)
    assert tuple(
        e.amount for e in result.personal.entries if "union_dues" in e.entry_id
    ) == (Decimal(10),)


def test_zero_recovery_has_no_postings() -> None:
    """A zero adjustment produces neither a line nor a ledger entry."""
    ctx = build_context(_req(3), bundled_repository(), bundled_policies())
    assert _recovery_adjustment(ctx, Decimal(0)) == ((), ())


@pytest.mark.parametrize(
    ("amount", "account"),
    [
        (Decimal(1), AccountKind.CREDIT_RECOVERY_SHORTFALL),
        (Decimal("0.50"), AccountKind.CREDIT_RECOVERY_SHORTFALL),
        (Decimal(-2), AccountKind.CREDIT_RECOVERIES),
    ],
)
def test_recovery_adjustment_routes_signed_amount(
    amount: Decimal, account: AccountKind
) -> None:
    """A positive shortfall is returned; a negative adjustment is recovered."""
    ctx = build_context(_req(3), bundled_repository(), bundled_policies())
    resolution = ctx.resolver.resolve("tax_credit_item", ctx.policy_context)
    assert resolution is not None
    (item,), (entry,) = _recovery_adjustment(ctx, amount)
    assert (item.quantity, item.amount) == (Decimal(1), amount)
    assert (entry.account, entry.amount) == (account, abs(amount))
    assert (entry.pay_item_kind, entry.policy_decision_id) == (
        "tax_credit_item",
        resolution.policy_id,
    )
