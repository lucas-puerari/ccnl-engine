"""Direct checks of postings for hourly pay percentages."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.hourly.postings.services import (
    percentage_postings,
)
from italian_payroll_engine.compensation.hourly.services import PercentageAmount
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req


@pytest.mark.parametrize("accrual", [Decimal(0), Decimal("142.00")])
def test_cash_and_optional_fund_postings(accrual: Decimal) -> None:
    """On a base of 1,000, 18.5% earns 185 and 14.2% accrues 142."""
    hourly = load_ccnl("edilizia-ance").parameters.hourly_pay
    assert hourly is not None
    clause = next(p for p in hourly.percentages if p.net_rate is not None)
    amount = PercentageAmount(
        clause, Decimal(1000), Decimal(".185"), Decimal(185), Decimal(".142"), accrual
    )
    ctx = build_context(_req(3), bundled_repository(), bundled_policies())
    items, entries = percentage_postings(ctx, amount, ("cash-policy", "fund-policy"))
    prefix = clause.code.lower()
    ids: tuple[str, ...] = (f"{prefix}_2026-03-regular",)
    figures: tuple[Decimal, ...] = (Decimal(185),)
    routes: tuple[tuple[AccountKind, str, str], ...] = (
        (AccountKind.CASH_EARNINGS, "hourly_percentage_earning", "cash-policy"),
    )
    if accrual:
        ids += (f"{prefix}_accrual_2026-03-regular",)
        figures += (Decimal(142),)
        routes += (
            (
                AccountKind.BILATERAL_FUND_EMPLOYEE,
                "employee_withholding_item",
                "fund-policy",
            ),
        )
    assert tuple(item.item_id for item in items) == ids
    assert tuple(item.amount for item in items) == figures
    assert all(
        (item.quantity, item.competence_period, item.payment_date)
        == (Decimal(1), ctx.cp, date(2026, 3, 27))
        for item in items
    )
    assert (
        tuple(
            (entry.account, entry.pay_item_kind, entry.policy_decision_id)
            for entry in entries
        )
        == routes
    )
    assert tuple(entry.entry_id for entry in entries) == ids
    assert tuple(entry.source_item_id for entry in entries) == ids
    assert tuple(entry.amount for entry in entries) == figures
    assert all(
        (entry.competence_period, entry.payment_date) == (ctx.cp, date(2026, 3, 27))
        for entry in entries
    )
