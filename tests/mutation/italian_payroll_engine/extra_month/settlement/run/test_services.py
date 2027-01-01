"""Advance reconciliation respects each resolved policy axis."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.settlement.run.services import (
    with_advance_adjustment,
)
from italian_payroll_engine.extra_month.settlement.services import ExtraMonthSettlement
from italian_payroll_engine.pay_item.policies import PolicyResolver, _Rule
from tests.mutation.italian_payroll_engine.extra_month.test_advance_rules import (
    _context,
    _opening,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _closing_context(*, contribution: str, tax: str) -> RunContext:
    """Build a closing context with a recovery under the supplied policy.

    Returns:
        Context recovering one twelfth of a 1,200 advance.
    """
    window = ExtraMonthWindow(
        ExtraMonthKind.FOURTEENTH,
        2026,
        date(2026, 11, 30),
        Decimal(10),
        weighted=Decimal(10),
        days_known=False,
        advance=(Decimal(12), Decimal(1200), Decimal(1200)),
    )
    ctx = _opening(_context(PayrollRun.regular(2026, 12)), window)
    rule = _Rule(
        policy_id="test/advance",
        policy_version="1",
        kinds=("extra_month_earning",),
        effective_from=date(2020, 1, 1),
        effective_until=None,
        tax=tax,
        contribution=contribution,
        tfr="included",
        cost="employee_cash",
        legal_basis="test",
    )
    return replace(ctx, resolver=PolicyResolver([rule]))


def test_excluded_contributions_leave_existing_inps_base_unchanged() -> None:
    """An excluded recovery does not enter the contribution base."""
    ctx = _closing_context(contribution="excluded", tax="ordinary")
    settled = with_advance_adjustment(ExtraMonthSettlement(inps_base=Decimal(17)), ctx)
    assert settled.inps_base == Decimal(17)


def test_exempt_tax_leaves_existing_irpef_base_unchanged() -> None:
    """An exempt recovery does not enter the ordinary tax base."""
    ctx = _closing_context(contribution="included", tax="exempt")
    settled = with_advance_adjustment(ExtraMonthSettlement(irpef_base=Decimal(23)), ctx)
    assert settled.irpef_base == Decimal(23)


def test_reconciliation_item_identifies_its_source() -> None:
    """The earning identifies the advance reconciliation as its source."""
    ctx = _closing_context(contribution="included", tax="ordinary")
    settled = with_advance_adjustment(ExtraMonthSettlement(), ctx)
    assert settled.items[0].source == "extra-month advance reconciliation"


def test_reconciliation_entry_records_resolved_policy() -> None:
    """The ledger retains the identifier of the policy applied to the recovery."""
    ctx = _closing_context(contribution="included", tax="ordinary")
    settled = with_advance_adjustment(ExtraMonthSettlement(), ctx)
    assert settled.entries[0].policy_decision_id == "test/advance"
