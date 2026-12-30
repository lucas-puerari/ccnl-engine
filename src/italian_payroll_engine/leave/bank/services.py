"""Banked overtime hours: credited to their account, those left paid.

The hours accrue in the year of the overtime to the bucket the CCNL names
(:class:`~italian_payroll_engine.leave.bank.models.OvertimeBank`).  Those of an own
account are paid on the CCNL's calendar deadline or after each accrual month
reaches the age named by the CCNL. A run takes only events of its own month,
so hours worked after the last pay was prepared are stated by calculating it again
from the same opening state.  Hours past that month in the opening balances are
paid by the first run: none is lost.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.accrual.ferie.rules import leave_year
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.bank.rules import conditional_payout
from italian_payroll_engine.leave.settlement.models import (
    PERMIT_DEADLINE,
    LeaveSettlement,
)
from italian_payroll_engine.leave.settlement.services import settle_leave
from italian_payroll_engine.working_time.inputs import OvertimeEvent
from italian_payroll_engine.working_time.overtime.policies import resolve_overtime_rate

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.leave.balance.models import LeaveBalance
    from italian_payroll_engine.leave.bank.models import OvertimeBank
    from italian_payroll_engine.leave.deadline.models import PermitDeadline
    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.leave.settlement.models import SettlementTerms
    from italian_payroll_engine.leave.types import LeaveBucket
    from italian_payroll_engine.run.types import PeriodId
    from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands

__all__ = ["BANKED_OVERTIME_LATE", "accrue_banked", "bank_payout", "bank_premiums"]

_ZERO = Decimal(0)
_ONE = Decimal(1)
_TWELVE = Decimal(12)

#: Notice of a run that pays hours their month of payment left open.
BANKED_OVERTIME_LATE = CalculationIssue(
    code="banked_overtime_paid_late",
    message=(
        "banked overtime was still open after the month the CCNL pays it with (the "
        "December of its year when it names no other); it is paid now, with the "
        "tax and the contributions of this run. To pay it on time, calculate that "
        "month again with the hours and use its closing state"
    ),
    status=CalculationStatus.PROVISIONAL,
    capability=PERMIT_DEADLINE,
    cause=IssueCause.CONDITION,
    blocks=False,
)


def accrue_banked(
    account: LeaveAccount,
    rules: LeaveRules,
    events: Iterable[object],
    bands: CCNLOvertimeBands | None = None,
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
            account = _credit_event(account, rules, bank, event, bands)
    return account


def _credit_event(
    account: LeaveAccount,
    rules: LeaveRules,
    bank: OvertimeBank,
    event: OvertimeEvent,
    bands: CCNLOvertimeBands | None,
) -> LeaveAccount:
    """Credit one banked event, preserving its overtime tier.

    Returns:
        The account with the event credited.

    Raises:
        InvalidInputError: When the bank does not accept the event tier.
    """
    if bank.kind_premiums and event.kind not in bank.kind_premiums:
        msg = f"the bank has no overtime tier for {event.kind.value}"
        raise InvalidInputError(msg, field="OvertimeEvent.kind", feature="leave")
    day = event.event_date
    month = None if bank.payout_after_months is None else day.month
    year = leave_year(rules, day) if month is None else day.year
    if bank.max_hours_per_year is not None:
        accrued = sum(
            (
                b.accrued
                for b in account.balances
                if b.bucket is bank.bucket and b.year == year
            ),
            _ZERO,
        )
        if accrued + event.hours > bank.max_hours_per_year:
            msg = "banked hours exceed the annual limit"
            raise InvalidInputError(msg, field="OvertimeEvent.hours", feature="leave")
    credit = bank.hours_credited.get(event.kind, _ONE)
    if bank.tier_bonus is not None and bands is not None:
        rate = resolve_overtime_rate(event, bands)
        credit = rate.multiplier * (_ONE + bank.tier_bonus)
    premium = bank.kind_premiums.get(event.kind)
    if bank.cashout_overtime and bands is not None:
        premium = resolve_overtime_rate(event, bands).multiplier - _ONE
    return account.credited(
        bank.bucket,
        year,
        event.hours * _TWELVE * credit,
        exact=True,
        premium=premium,
        accrual_month=month,
    )


def bank_premiums(
    account: LeaveAccount, bank: OvertimeBank | None
) -> dict[LeaveBucket, Decimal]:
    """Return the weighted premium of unspent bank hours, by their own tiers.

    Returns:
        No override without tier rules or unspent hours; otherwise the
        weighted bonus of the residual hours plus the late-settlement extra.

    Raises:
        InvalidInputError: When the imported balance lacks its overtime tier.
    """
    if bank is None or not (bank.kind_premiums or bank.cashout_overtime):
        return {}
    due = [
        b
        for b in account.unsettled()
        if b.bucket is bank.bucket and b.residual_twelfths > _ZERO
    ]
    total = sum((b.residual_twelfths for b in due), _ZERO)
    if not total:
        return {}
    if any(b.premium_twelfths is None for b in due):
        msg = "banked hours need their overtime tier in the opening balance"
        raise InvalidInputError(
            msg, field="LeaveBalance.premium_twelfths", feature="leave"
        )
    bonus = sum((b.premium_twelfths or _ZERO for b in due), _ZERO)
    return {bank.bucket: bonus / total + bank.unused_extra}


def bank_payout(
    account: LeaveAccount,
    terms: SettlementTerms,
    period: PeriodId,
    service_lapsed_hours: Decimal | None = None,
    overtime_hourly_amount: Decimal | None = None,
) -> LeaveSettlement | None:
    """Pay the banked hours left at the month the CCNL pays them with.

    Returns:
        The payment, by the run of that month, of the hours it is of and, by
        any run, of those it left open, with a notice; ``None`` without an own
        account or without hours left.
    """
    rules = terms.leave.rules
    bank = None if rules is None else rules.banked_overtime
    deadline = None if bank is None else bank.deadline
    if bank is None or deadline is None:
        return None
    if bank.service_conditional_payout:
        return conditional_payout(
            account, terms, period, bank, service_lapsed_hours, overtime_hourly_amount
        )
    if bank.payout_after_months is not None:
        return _rolling_payout(
            account, terms, period, bank, deadline, bank.payout_after_months
        )
    on_time = period.month == deadline.carry_until_month
    last = period.year - deadline.carry_years
    if period.month < deadline.carry_until_month:
        last -= 1
    due = tuple(
        b
        for b in account.unsettled()
        if b.bucket is bank.bucket and b.year <= last and b.residual_twelfths
    )
    return _pay_due(
        account,
        terms,
        bank,
        deadline,
        due,
        not on_time or any(b.year < last for b in due),
    )


def _rolling_payout(
    account: LeaveAccount,
    terms: SettlementTerms,
    period: PeriodId,
    bank: OvertimeBank,
    deadline: PermitDeadline,
    months: int,
) -> LeaveSettlement | None:
    """Settle the residual cohorts whose monthly anniversaries have arrived.

    Returns:
        The payout or missing-vintage decision, or ``None`` if nothing is due.
    """
    due: list[LeaveBalance] = []
    late = False
    for balance in account.unsettled():
        if balance.bucket is not bank.bucket or balance.residual_twelfths <= _ZERO:
            continue
        month = balance.accrual_month
        if month is None:
            return _missing_vintage(account, terms, deadline)
        age = (period.year - balance.year) * 12 + period.month - month
        if age >= months:
            due.append(balance)
            late |= age > months
    return _pay_due(account, terms, bank, deadline, tuple(due), late)


def _missing_vintage(
    account: LeaveAccount, terms: SettlementTerms, deadline: PermitDeadline
) -> LeaveSettlement:
    """Keep the rolling bank open when imported hours have no accrual month.

    Returns:
        A provisional settlement identifying the missing opening fact.
    """
    source = None if deadline.provenance is None else deadline.provenance.location
    code = "banked_overtime_accrual_month_missing"
    return LeaveSettlement(
        account=account,
        decision=CalculationDecision(
            capability=PERMIT_DEADLINE,
            status=CalculationStatus.PROVISIONAL,
            reason_code=code,
            rule=f"{terms.leave.ruleset}:work_rules.leave_rules.banked_overtime",
            rule_version=terms.leave.version,
            source=source,
        ),
        issues=(
            CalculationIssue(
                code=code,
                message=(
                    "Split the opening overtime bank by accrual month and state "
                    "LeaveBalance.accrual_month"
                ),
                status=CalculationStatus.PROVISIONAL,
                capability=PERMIT_DEADLINE,
                source=source,
                fact="leave_balances",
                blocks=False,
            ),
        ),
    )


def _pay_due(
    account: LeaveAccount,
    terms: SettlementTerms,
    bank: OvertimeBank,
    deadline: PermitDeadline,
    due: tuple[LeaveBalance, ...],
    late: bool,
) -> LeaveSettlement | None:
    """Pay selected balances and preserve everything else in the account.

    Returns:
        A settlement with a notice if an actual payment is overdue.
    """
    if not due:
        return None
    payable = LeaveAccount(due, account.known)
    settlement = settle_leave(
        payable,
        replace(
            terms,
            deadline=deadline,
            premiums={**terms.premiums, **bank_premiums(payable, bank)},
        ),
    )
    return replace(
        settlement,
        account=account.with_balances(*settlement.account.balances),
        issues=(*settlement.issues, BANKED_OVERTIME_LATE)
        if late and settlement.items
        else settlement.issues,
    )
