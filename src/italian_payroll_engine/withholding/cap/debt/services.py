"""Settle a payroll cash shortfall after the statutory withholding caps."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.services import _make_entry
from italian_payroll_engine.withholding.cap.services import run_net

if TYPE_CHECKING:
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.period.context.services import RunContext

CAPABILITY = "net_pay_debt"
_ZERO = Decimal(0)


@dataclass(frozen=True)
class NetPayDebt:
    """Net-only adjustment and the debt left, including on the last payslip."""

    residual: Decimal = _ZERO
    carried: Decimal = _ZERO
    entries: tuple[LedgerEntry, ...] = ()
    decisions: tuple[CalculationDecision, ...] = ()
    issues: tuple[CalculationIssue, ...] = ()


def settle_net_pay_debt(
    ctx: RunContext, entries: tuple[LedgerEntry, ...]
) -> NetPayDebt:
    """Carry uncovered deductions or recover opening debt from the remaining net.

    The adjustment changes neither the deductions originally due nor their bases
    or remittance. A final residual is reported but is not a payroll carry.

    Returns:
        The net-only posting, debt balance and any shortfall or residual issue.
    """
    opening = ctx.opening.cash.obligations.net_pay_debt
    net = run_net(entries)
    shortfall = max(_ZERO, -net)
    recovered = min(opening, max(_ZERO, net))
    residual = opening + shortfall - recovered
    period = ctx.request.employment_period
    ended = None if period is None else period.ended_on
    final = ctx.installment_run.final or (
        ended is not None and ctx.opening.accrual.employment_closed(ended)
    )
    posted: tuple[LedgerEntry, ...] = ()
    decisions: tuple[CalculationDecision, ...] = ()
    if shortfall or recovered:
        account = (
            AccountKind.NET_PAY_SHORTFALL
            if shortfall
            else AccountKind.NET_PAY_DEBT_RECOVERY
        )
        item_id = f"{account.value}_{ctx.run_id}"
        posted = (
            _make_entry(
                item_id,
                item_id,
                "employee_withholding_item",
                ctx.cp,
                ctx.request.payment_date,
                account,
                shortfall + recovered,
            ),
        )
        decisions = (
            CalculationDecision(
                capability=CAPABILITY,
                status=CalculationStatus.FINAL,
                reason_code=account.value,
                rule=CAPABILITY,
                rule_version="1",
                inputs={"opening_debt": opening, "net_before_debt": net},
                amount=shortfall + recovered,
            ),
        )
    issues: tuple[CalculationIssue, ...] = ()
    if final and residual:
        issues = (
            CalculationIssue(
                code="net_pay_debt_residual",
                capability=CAPABILITY,
                message=(
                    f"the final pay leaves {residual} of payroll debt "
                    "to settle outside payroll"
                ),
                status=CalculationStatus.PROVISIONAL,
                cause=IssueCause.CONDITION,
            ),
        )
    elif shortfall:
        issues = (
            CalculationIssue(
                code="net_pay_debt_carried",
                capability=CAPABILITY,
                message=(
                    f"this pay leaves {shortfall} of new payroll debt to recover "
                    "from later payslips; INPS contributions are remitted in full"
                ),
                status=CalculationStatus.PROVISIONAL,
                cause=IssueCause.CONDITION,
                blocks=False,
            ),
        )
    return NetPayDebt(residual, _ZERO if final else residual, posted, decisions, issues)
