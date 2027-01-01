"""The signed somma esente and its policy-backed ledger entry."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.pay_item.selection.policies import CompetencePeriod
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.tax_credit.somma_esente.posting.services import (
    SommaEsentePosting,
    postings,
)


@pytest.mark.parametrize(
    ("amount", "account", "item_id", "ledger_amount"),
    [
        (18, AccountKind.CREDITS, "somma_esente_june", 18),
        (-9, AccountKind.CREDIT_RECOVERIES, "somma_esente_recovery_june", 9),
        (0, None, None, 0),
    ],
)
def test_posting_uses_one_unit_and_the_tax_credit_policy(
    amount: int, account: AccountKind | None, item_id: str | None, ledger_amount: int
) -> None:
    """A €9 recovery is a negative payslip item with a positive ledger amount."""
    day = date(2026, 6, 27)
    competence = CompetencePeriod(year=2026, month=6)
    context = PolicyContext(2026, day)
    resolver = bundled_policies()
    where = SommaEsentePosting(resolver, context, competence, day, "june")
    items, entries = postings(Decimal(amount), where)
    if account is None:
        assert (items, entries) == ((), ())
        return
    resolution = resolver.resolve("tax_credit_item", context)
    assert resolution is not None
    (item,), (entry,) = items, entries
    assert (item.quantity, item.amount) == (Decimal(1), Decimal(amount))
    assert item.item_id == entry.pay_item_id == item_id
    assert (entry.account, entry.amount) == (account, Decimal(ledger_amount))
    assert (entry.pay_item_kind, entry.policy_decision_id, entry.remittance_code) == (
        "tax_credit_item",
        resolution.policy_id,
        "1704",
    )
