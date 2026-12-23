"""Banked overtime hours: credited to their account, those left paid.

The hours accrue in the year of the overtime to the bucket the CCNL names
(:class:`~ccnl_engine.leave.bank.models.OvertimeBank`).  Those of an own
account are paid with the December pay of their year.  A run takes the events
of its own month alone, so hours worked after the December pay was prepared are
stated by calculating December again from the same opening state.  Hours of an
earlier year in the opening balances are paid by the first run: none is lost.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.leave.balance.models import LeaveAccount
from ccnl_engine.leave.settlement.services import settle_leave
from ccnl_engine.working_time.inputs import OvertimeEvent

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ccnl_engine.leave.models import LeaveRules
    from ccnl_engine.leave.settlement.models import LeaveSettlement, SettlementTerms
    from ccnl_engine.run.types import PeriodId

__all__ = ["accrue_banked", "bank_payout"]

_TWELVE = Decimal(12)


def accrue_banked(
    account: LeaveAccount, rules: LeaveRules, events: Iterable[object]
) -> LeaveAccount:
    """Return ``account`` with the banked overtime hours of ``events`` credited.

    Returns:
        The account with the hours of each banked overtime event accrued on
        the bucket of ``rules.banked_overtime`` in the year of the event;
        unchanged when the rules name none.
    """
    bank = rules.banked_overtime
    if bank is None:
        return account
    for event in events:
        if isinstance(event, OvertimeEvent) and event.banked:
            account = account.credited(
                bank.bucket,
                event.event_date.year,
                event.hours * _TWELVE,
                exact=True,
            )
    return account


def bank_payout(
    account: LeaveAccount, terms: SettlementTerms, period: PeriodId
) -> LeaveSettlement | None:
    """Pay the banked hours left at the end of their year.

    Returns:
        The payment, by a December run, of the hours of its year and, by any
        run, of those of an earlier year; ``None`` without an own account or
        without hours left.
    """
    rules = terms.leave.rules
    bank = None if rules is None else rules.banked_overtime
    deadline = None if bank is None else bank.deadline
    if bank is None or deadline is None:
        return None
    last = (
        period.year if period.month == deadline.carry_until_month else period.year - 1
    )
    due = tuple(
        b
        for b in account.unsettled()
        if b.bucket is bank.bucket and b.year <= last and b.residual_twelfths
    )
    if not due:
        return None
    settlement = settle_leave(
        LeaveAccount(due, account.known), replace(terms, deadline=deadline)
    )
    return replace(
        settlement, account=account.with_balances(*settlement.account.balances)
    )
