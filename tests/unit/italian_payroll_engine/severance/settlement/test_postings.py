"""Direct checks of the TFR settlement line and its two ledger postings."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.ledger.remittance.models import SEVERANCE_WITHHOLDING
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.pay_item.selection.policies import CompetencePeriod
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.severance.settlement.posting.services import _postings
from italian_payroll_engine.severance.settlement.services import TfrSettlement

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def test_payout_and_tax_carry_the_same_policy_with_one_payslip_unit() -> None:
    """One €1,100 payout and €253 withholding at 23%, not two payout units."""
    day = date(2026, 3, 27)
    policy = PolicyContext(2026, day)
    resolver = bundled_policies()
    resolution = resolver.resolve("tfr_settlement_item", policy)
    assert resolution is not None
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            resolver=resolver,
            policy_context=policy,
            cp=CompetencePeriod(year=2026, month=3),
            contract=SimpleNamespace(tctx=SimpleNamespace(payment=day)),
        ),
    )

    (item,), (payout, tax) = _postings(
        ctx, "event", TfrSettlement(Decimal(1100), None, tax=Decimal(253))
    )

    assert (item.quantity, item.amount) == (Decimal(1), Decimal(1100))
    assert (payout.amount, payout.account, payout.policy_decision_id) == (
        Decimal(1100),
        AccountKind.TFR_SETTLEMENT,
        resolution.policy_id,
    )
    assert (tax.amount, tax.account, tax.policy_decision_id, tax.remittance_code) == (
        Decimal(253),
        AccountKind.SEPARATE_TAX,
        resolution.policy_id,
        SEVERANCE_WITHHOLDING,
    )


def test_a_payout_without_computed_tax_posts_no_separate_tax() -> None:
    """The 1,100 euro go out alone: no withholding entry is made up."""
    day = date(2026, 3, 27)
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            resolver=bundled_policies(),
            policy_context=PolicyContext(2026, day),
            cp=CompetencePeriod(year=2026, month=3),
            contract=SimpleNamespace(tctx=SimpleNamespace(payment=day)),
        ),
    )

    _, entries = _postings(ctx, "event", TfrSettlement(Decimal(1100), None, tax=None))

    assert [(entry.account, entry.amount) for entry in entries] == [
        (AccountKind.TFR_SETTLEMENT, Decimal(1100))
    ]
