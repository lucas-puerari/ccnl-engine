"""What the indemnity of the residual leave is paid from, and what it pays."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date

    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )
    from italian_payroll_engine.leave.balance.models import LeaveAccount
    from italian_payroll_engine.leave.deadline.models import PermitDeadline
    from italian_payroll_engine.leave.handlers import LeaveTerms
    from italian_payroll_engine.leave.types import LeaveBucket
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import CompetencePeriod, PayItem
    from italian_payroll_engine.pay_item.policies import PolicyContext, PolicyResolver
    from italian_payroll_engine.working_time.hourly.policies import HourlyBase

__all__ = [
    "PERMIT_DEADLINE",
    "TERMINATION_RESIDUAL_LEAVE",
    "LeaveSettlement",
    "SettlementTerms",
]

#: Capability of the indemnity for the residual leave.
TERMINATION_RESIDUAL_LEAVE = "termination_residual_leave"
#: Capability of the permits paid at the deadline of their year.
PERMIT_DEADLINE = "leave"
_ZERO = Decimal(0)


@dataclass(frozen=True)
class SettlementTerms:
    """What the indemnity of a run that closes the employment is paid from.

    Attributes:
        leave: Leave rules of the CCNL, with its ruleset.
        monthly_pay: Monthly pay of a fully employed month (the retribuzione
            di fatto the CCNL divides).
        hourly_divisor: Hourly divisor of the CCNL on the run date, ``None``
            when not in force.
        part_time_ratio: Weekly over full-time hours of a part-time worker,
            ``None`` for a full-time worker: the hourly quota of a permit is
            that of the full-time pay.
        competence_period: Competence period of the run.
        payment_date: Payment date of the run.
        tag: Run identifier, the tag of the item ids.
        resolver: Policy resolver of the pay-item kinds.
        context: Context the policy is resolved in.
        hourly_pay_elements: Caller-stated additional hourly remuneration,
            ``None`` when unknown; read only for a deadline requiring it.
        deadline: The deadline the permits are paid at
            (``LeaveRules.permit_deadline``), ``None`` at the end of the
            employment.
        premiums: Premium the hours of a bucket are paid with on top of
            the quota (the overtime premium of the flexibility permits).
        ferie_day_extra: Amount added to each residual day of ferie on top
            of its share of the monthly pay (Assaeroporti G24 c. 4; Chimica
            art. 10, the average shift premium).
        hours_shares: What a day left of a bucket is worth in days of the pay
            in force, by the hours it matured at; one for the buckets not in it.
        recover_excess: Whether the employer withholds the ferie taken beyond
            the accrual, where the CCNL allows it; ``None`` when not stated.
        outside_tfr: The elements of ``monthly_pay`` the TFR leaves out.
        full_time_hours_pay: Hours-proportional monthly pay at full time.
        full_time_hours_outside_tfr: Its elements excluded from the TFR.
        vertical_ferie_pay: Full-time monthly basis for residual ferie whose
            days were prorated by the vertical schedule.
        hour_bases: The hour the permits of a bucket are paid at, when not
            the monthly pay over the divisor (``OvertimeBank.overtime_hour``).
    """

    leave: LeaveTerms
    monthly_pay: Decimal
    hourly_divisor: Decimal | None
    part_time_ratio: Decimal | None
    competence_period: CompetencePeriod
    payment_date: date
    tag: str
    resolver: PolicyResolver
    context: PolicyContext
    deadline: PermitDeadline | None = None
    hourly_pay_elements: Decimal | None = None
    premiums: Mapping[LeaveBucket, Decimal] = field(default_factory=dict)
    ferie_day_extra: Decimal = Decimal(0)
    recover_excess: bool | None = None
    leave_cashout_eligible: bool | None = None
    hours_shares: Mapping[LeaveBucket, Decimal] = field(default_factory=dict)
    outside_tfr: Decimal = Decimal(0)
    full_time_hours_pay: Decimal = Decimal(0)
    full_time_hours_outside_tfr: Decimal = Decimal(0)
    vertical_ferie_pay: Decimal | None = None
    hour_bases: Mapping[LeaveBucket, HourlyBase] = field(default_factory=dict)


@dataclass(frozen=True)
class LeaveSettlement:
    """Indemnity of the residual leave, the bases it enters and its decision.

    Attributes:
        account: The leave account after the settlement.
        decision: The ``termination_residual_leave`` decision.
        items: One leave settlement item per bucket paid.
        entries: Cash-earning ledger entries of the items.
        inps_base: Amount entering the INPS contribution base.
        tfr_base: Amount entering the TFR base.
        irpef_base: Amount entering the ordinary IRPEF base.
        issues: Facts missing to pay the indemnity.
    """

    account: LeaveAccount
    decision: CalculationDecision
    items: tuple[PayItem, ...] = ()
    entries: tuple[LedgerEntry, ...] = ()
    inps_base: Decimal = _ZERO
    tfr_base: Decimal = _ZERO
    irpef_base: Decimal = _ZERO
    issues: tuple[CalculationIssue, ...] = field(default=())
