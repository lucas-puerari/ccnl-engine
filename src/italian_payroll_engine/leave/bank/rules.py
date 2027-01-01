"""Pay only bank hours whose rest the caller says service prevented."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.settlement.models import LeaveSettlement
from italian_payroll_engine.leave.settlement.services import settle_leave

if TYPE_CHECKING:
    from italian_payroll_engine.leave.bank.models import OvertimeBank
    from italian_payroll_engine.leave.deadline.models import PermitDeadline
    from italian_payroll_engine.leave.settlement.models import SettlementTerms
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
    from italian_payroll_engine.run.types import PeriodId

_ZERO = Decimal(0)
_TWELVE = Decimal(12)


def conditional_payout(
    account: LeaveAccount,
    terms: SettlementTerms,
    period: PeriodId,
    bank: OvertimeBank,
    hours: Decimal | None,
    hourly_amount: Decimal | None,
) -> LeaveSettlement | None:
    """Settle eligible hours after the deadline, leaving all other hours to rest.

    Returns:
        The partial settlement or a notice when a necessary caller fact is
        missing; ``None`` before the deadline or with no remaining hours.
        Hours that are not paid stay on the account.

    Raises:
        InvalidInputError: When the stated hours exceed the eligible balance.
    """
    deadline = cast("PermitDeadline", bank.deadline)
    last = period.year - deadline.carry_years
    if period.month < deadline.carry_until_month:
        last -= 1
    due = tuple(
        b
        for b in account.unsettled()
        if b.bucket is bank.bucket and b.year <= last and b.residual_twelfths > _ZERO
    )
    if not due:
        return None
    if hours is None:
        return _missing(account, terms, bank, "bank_service_lapsed_hours")
    if hours <= _ZERO:
        return None
    if hours * _TWELVE > sum((b.residual_twelfths for b in due), _ZERO):
        msg = "service-prevented hours exceed the bank hours eligible for payout"
        raise InvalidInputError(
            msg, field="EmployerProfile.bank_service_lapsed_hours", feature="leave"
        )
    if hourly_amount is None:
        return _missing(account, terms, bank, "bank_overtime_hourly_amount")
    payable = LeaveAccount(
        (LeaveBalance(bank.bucket, last, hours * _TWELVE, _ZERO),), account.known
    )
    settlement = settle_leave(
        payable,
        replace(
            terms,
            deadline=deadline,
            monthly_pay=hourly_amount,
            hourly_divisor=Decimal(1),
            part_time_ratio=None,
        ),
    )
    unpaid = settlement.decision.status is CalculationStatus.INCOMPLETE
    return replace(
        settlement,
        account=account if unpaid else account.taken(bank.bucket, last, hours),
    )


def _missing(
    account: LeaveAccount, terms: SettlementTerms, bank: OvertimeBank, fact: str
) -> LeaveSettlement:
    """Return a non-blocking notice while withholding uncertain bank pay.

    Returns:
        The unchanged account and an issue naming the missing fact.
    """
    source = cast("RuleProvenance", bank.year_end).location
    issue = CalculationIssue(
        code="bank_payout_fact_missing",
        message=f"State EmployerProfile.{fact} to pay service-prevented bank hours",
        status=CalculationStatus.PROVISIONAL,
        source=source,
        fact=fact,
        capability="leave",
        blocks=False,
    )
    return LeaveSettlement(
        account=account,
        decision=CalculationDecision(
            capability="leave",
            status=CalculationStatus.PROVISIONAL,
            reason_code="bank_payout_fact_missing",
            rule=f"{terms.leave.ruleset}:work_rules.leave_rules.banked_overtime",
            rule_version=terms.leave.version,
            source=source,
        ),
        issues=(issue,),
    )
