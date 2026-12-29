"""Pay items and ledger entries of a percentage on the hours worked."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import (
    EmployeeWithholdingItem,
    HourlyPercentageEarning,
)
from italian_payroll_engine.pay_item.services import _make_entry

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.hourly.services import PercentageAmount
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["percentage_postings"]

_ZERO = Decimal(0)
_ONE = Decimal(1)
_KIND = "hourly_percentage_earning"
_ACCRUAL_KIND = "employee_withholding_item"


def percentage_postings(
    ctx: RunContext, amount: PercentageAmount, policies: tuple[str, str]
) -> tuple[tuple[PayItem, ...], tuple[LedgerEntry, ...]]:
    """Return the earning of one percentage and the accrual withheld from it.

    Returns:
        The earning on ``CASH_EARNINGS``, then the Cassa Edile accrual on
        ``BILATERAL_FUND_EMPLOYEE`` when it has one.
    """
    payment = ctx.contract.tctx.payment
    clause = amount.percentage
    item_id = f"{clause.code.lower()}_{ctx.run_id}"
    items: list[PayItem] = [
        HourlyPercentageEarning(
            item_id=item_id,
            competence_period=ctx.cp,
            payment_date=payment,
            quantity=_ONE,
            amount=amount.amount,
            source=f"{clause.description}: {amount.rate} of {amount.base}",
        )
    ]
    entries = [
        _make_entry(
            item_id,
            item_id,
            _KIND,
            ctx.cp,
            payment,
            AccountKind.CASH_EARNINGS,
            amount.amount,
            policy_id=policies[0],
        )
    ]
    if amount.accrual > _ZERO:
        accrual_id = f"{clause.code.lower()}_accrual_{ctx.run_id}"
        items.append(
            EmployeeWithholdingItem(
                item_id=accrual_id,
                competence_period=ctx.cp,
                payment_date=payment,
                quantity=_ONE,
                amount=amount.accrual,
                source=f"Cassa Edile accrual: {amount.net_rate} of {amount.base}",
            )
        )
        entries.append(
            _make_entry(
                accrual_id,
                accrual_id,
                _ACCRUAL_KIND,
                ctx.cp,
                payment,
                AccountKind.BILATERAL_FUND_EMPLOYEE,
                amount.accrual,
                policy_id=policies[1],
            )
        )
    return tuple(items), tuple(entries)
