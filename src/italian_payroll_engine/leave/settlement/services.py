"""Indemnity for the leave left at the end of the employment.

D.Lgs. 66/2003 art. 10 c. 2 forbids paying the four weeks of ferie in place
of the time off "salvo il caso di risoluzione del rapporto di lavoro": the
run that closes the employment pays every residual of the account, at the
basis of the CCNL
(:class:`~italian_payroll_engine.leave.settlement.basis.models.LeaveTermination`),
as a ``leave_settlement_item`` (ordinary IRPEF, INPS and TFR base, policy
``it/leave/settlement``) and settles the balances: a later run pays nothing.

Each bucket is settled on its own.  One taken beyond its accrual, or left
without a basis in the CCNL, stays out with a blocker that names it, and the
others are paid.  The excess of a bucket is not set off against what is left
of another: the clauses read hold no such set-off.

The ``termination_residual_leave`` decision of a closing run is final on
exact balances, provisional on an estimate, incomplete with a bucket left out.
Nothing is paid when the CCNL accrues no leave or gives no indemnity basis, or
the imported balances miss the previous provider's leave.  Where the CCNL lets
the employer withhold the ferie taken in excess
(``LeaveTermination.excess_recovery``), the caller states the choice
(``EmploymentPeriod.recover_excess_ferie``): withheld, a negative item at the
same day of pay; not withheld, nothing; not stated, the ferie stay out.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.element.indemnity.rules import in_tfr
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.leave.reduction.services import reduction_cashout_notice
from italian_payroll_engine.leave.settlement.decision.services import (
    settlement_decision as _decision,
)
from italian_payroll_engine.leave.settlement.models import (
    LeaveSettlement,
    SettlementTerms,
)
from italian_payroll_engine.leave.settlement.rules import (
    basis_of,
    faults_of,
    quota_of,
    reduction_cashout_due,
)
from italian_payroll_engine.leave.settlement.unsettled.rules import (
    HOURLY_ELEMENTS_UNKNOWN,
    LEAVE_HISTORY_UNKNOWN,
    bucket_issues,
    whole_issues,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.pay_item.facade import LeaveSettlementItem, PayItem
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import (
    _make_entry,
    _require_resolution,
    _treatment_from_resolution,
)

if TYPE_CHECKING:
    from italian_payroll_engine.leave.balance.models import LeaveAccount
    from italian_payroll_engine.leave.models import LeaveRules

__all__ = ["LEAVE_HISTORY_UNKNOWN", "settle_leave"]

_KIND = "leave_settlement_item"
_ZERO = Decimal(0)
_TWELVE = Decimal(12)
_ONE = Decimal(1)


def _residuals(
    account: LeaveAccount, terms: SettlementTerms
) -> dict[LeaveBucket, Decimal]:
    """Return the residual twelfths of each bucket not yet settled.

    Returns:
        Bucket to the sum of the residual twelfths of its balances.
    """
    residuals: dict[LeaveBucket, Decimal] = {}
    include_reduction = reduction_cashout_due(terms)
    for balance in account.unsettled():
        if (
            not include_reduction
            and balance.bucket is LeaveBucket.WORKING_TIME_REDUCTION
        ):
            continue
        residuals[balance.bucket] = (
            residuals.get(balance.bucket, _ZERO) + balance.residual_twelfths
        )
    return residuals


def _blocking_reason(
    rules: LeaveRules | None,
    account: LeaveAccount,
    residuals: dict[LeaveBucket, Decimal],
    terms: SettlementTerms,
) -> str | None:
    """Return why no bucket can be settled, ``None`` when some may.

    Returns:
        The reason code of an incomplete decision.
    """
    if rules is None or not rules.buckets:
        return "leave_accrual_not_modelled"
    if basis_of(rules, terms) is None and not terms.hour_bases:
        return "termination_basis_not_sourced"
    if not account.known:
        return LEAVE_HISTORY_UNKNOWN.code
    if (
        terms.deadline is not None
        and terms.deadline.hourly_elements
        and terms.hourly_pay_elements is None
        and any(value > _ZERO for value in residuals.values())
    ):
        return HOURLY_ELEMENTS_UNKNOWN.code
    return None


def _posting(
    bucket: LeaveBucket,
    twelfths: Decimal,
    rules: LeaveRules,
    terms: SettlementTerms,
    policy_id: str,
) -> tuple[LeaveSettlementItem, LedgerEntry, Decimal]:
    """Return the indemnity of the residual ``twelfths`` of ``bucket``.

    An excess, below zero, is withheld: a negative amount of its days.

    Returns:
        The pay item, its entry on ``CASH_EARNINGS`` and the divisor.
    """
    divisor, pay = quota_of(bucket, rules, terms, residual=twelfths > _ZERO)
    premium = _ONE + terms.premiums.get(bucket, _ZERO)
    premium *= terms.hours_shares.get(bucket, _ONE)
    amount = money(twelfths * pay * premium / (_TWELVE * divisor))
    item_id = f"leave_{bucket}_{terms.tag}"
    when = "termination" if terms.deadline is None else "the deadline"
    left = "residual" if twelfths > _ZERO else "excess"
    item = LeaveSettlementItem(
        item_id=item_id,
        competence_period=terms.competence_period,
        payment_date=terms.payment_date,
        quantity=abs(twelfths) / _TWELVE,
        amount=amount,
        source=f"{left} {bucket} at {when}, {bucket.unit}",
    )
    entry = _make_entry(
        item_id,
        item_id,
        _KIND,
        terms.competence_period,
        terms.payment_date,
        AccountKind.CASH_EARNINGS,
        amount,
        policy_id=policy_id,
    )
    return item, entry, divisor


def _found(
    account: LeaveAccount,
    sound: dict[LeaveBucket, Decimal],
    terms: SettlementTerms,
    faults: dict[LeaveBucket, str],
) -> tuple[CalculationStatus, str]:
    """Return the status and the reason of a settlement that ran.

    Returns:
        Incomplete for the first of the ``faults``; provisional
        (``residual_leave_estimated``) when inexact; else final:
        ``excess_leave_recovered`` or ``excess_leave_waived`` with ferie in
        excess, ``residual_leave_paid`` or ``no_residual_leave``.
    """
    if faults:
        return CalculationStatus.INCOMPLETE, next(iter(faults.values()))
    if not all(b.exact for b in account.unsettled()):
        return CalculationStatus.PROVISIONAL, "residual_leave_estimated"
    if any(value < _ZERO for value in sound.values()):
        waived = not terms.recover_excess
        reason = "excess_leave_waived" if waived else "excess_leave_recovered"
        return CalculationStatus.FINAL, reason
    paid = any(value > _ZERO for value in sound.values())
    return CalculationStatus.FINAL, (
        "residual_leave_paid" if paid else "no_residual_leave"
    )


def _settled_but(account: LeaveAccount, faults: dict[LeaveBucket, str]) -> LeaveAccount:
    """Return the account settled, the buckets of the ``faults`` left open.

    Returns:
        A new account.
    """
    paid = tuple(b for b in account.balances if b.bucket not in faults)
    return account.with_balances(*replace(account, balances=paid).settled().balances)


def _settled(
    residuals: dict[LeaveBucket, Decimal], terms: SettlementTerms
) -> dict[LeaveBucket, Decimal]:
    """Return the residuals the run pays or withholds.

    Returns:
        Those above zero, and the excess when the employer recovers it.
    """
    return {
        bucket: value
        for bucket, value in residuals.items()
        if value > _ZERO or (value < _ZERO and terms.recover_excess)
    }


def _paid_with_hours(
    terms: SettlementTerms, residuals: dict[LeaveBucket, Decimal]
) -> bool:
    """Return whether each hour of work paid the leave and none is left.

    Returns:
        True for a pay by the hour that holds the leave, with no residual.
    """
    return terms.leave.with_hours and not any(residuals.values())


def _cashout_not_declared(
    account: LeaveAccount,
    terms: SettlementTerms,
    inputs: dict[str, Decimal | str],
) -> LeaveSettlement | None:
    """Leave a conditionally payable residual untouched without eligibility.

    Returns:
        The zero-payment settlement and article notice, or ``None`` when the
        rule does not require the fact or the caller declared eligibility.
    """
    rules = terms.leave.rules
    basis = None if rules is None else rules.termination
    if (
        terms.deadline is not None
        or basis is None
        or not basis.requires_cashout_eligibility
        or terms.leave_cashout_eligible is True
    ):
        return None
    provenance = basis.provenance
    location = None if provenance is None else provenance.location
    section = "termination clause" if location is None else location.section
    notice = CalculationIssue(
        code="leave_cashout_eligibility_not_declared",
        capability="termination_residual_leave",
        message=(
            f"{section}: unspent leave is payable only on a qualifying "
            "termination; declare EmploymentPeriod.leave_cashout_eligible "
            "when service needs or an impossibility not attributable to the "
            "worker prevented its use"
        ),
        status=CalculationStatus.PROVISIONAL,
        source=location,
        cause=IssueCause.CONDITION,
        blocks=False,
    )
    nil = _decision(
        terms, CalculationStatus.PROVISIONAL, "leave_cashout_ineligible", inputs, _ZERO
    )
    return LeaveSettlement(account=account, decision=nil, issues=(notice,))


def settle_leave(account: LeaveAccount, terms: SettlementTerms) -> LeaveSettlement:
    """Settle a termination only after any required eligibility is declared.

    Returns:
        The cashout, or a zero-payment settlement with the article notice.
    """
    residuals = _residuals(account, terms)
    inputs: dict[str, Decimal | str] = {
        f"{bucket}_residual": value / _TWELVE for bucket, value in residuals.items()
    }
    settled = _cashout_not_declared(account, terms, inputs)
    return _settle_leave(account, terms, residuals) if settled is None else settled


def _settle_leave(
    account: LeaveAccount, terms: SettlementTerms, residuals: dict[LeaveBucket, Decimal]
) -> LeaveSettlement:
    """Pay the residual leave of ``account`` on the run that closes the employment.

    Returns:
        The items, entries and bases with the account settled, but the buckets
        that cannot be, each with its blocker; nothing paid without a rule.
    """
    rules = terms.leave.rules
    inputs: dict[str, Decimal | str] = {
        f"{bucket}_residual": value / _TWELVE for bucket, value in residuals.items()
    }
    if _paid_with_hours(terms, residuals):
        code = "leave_paid_with_hours"
        nil = _decision(terms, CalculationStatus.FINAL, code, inputs, _ZERO)
        return LeaveSettlement(account=account, decision=nil)
    reason = _blocking_reason(rules, account, residuals, terms)
    if reason is not None or rules is None:
        return LeaveSettlement(
            account=account,
            decision=_decision(
                terms, CalculationStatus.INCOMPLETE, str(reason), inputs, None
            ),
            issues=whole_issues(str(reason)),
        )
    faults = faults_of(rules, residuals, terms)
    sound = {b: value for b, value in residuals.items() if b not in faults}
    resolution = _require_resolution(terms.resolver, _KIND, terms.context)
    treatment = _treatment_from_resolution(resolution)
    items: list[PayItem] = []
    entries: list[LedgerEntry] = []
    tfr_base = _ZERO
    for bucket, twelfths in _settled(sound, terms).items():
        item, entry, divisor = _posting(
            bucket, twelfths, rules, terms, resolution.policy_id
        )
        inputs[f"{bucket}_divisor"] = divisor
        if bucket in terms.hours_shares:
            inputs[f"{bucket}_hours_share"] = terms.hours_shares[bucket]
        items.append(item)
        entries.append(entry)
        if rules.settlement_in_tfr(bucket, policy=treatment.tfr):
            tfr_base += in_tfr(item.amount, terms.monthly_pay, terms.outside_tfr)
    total = sum((i.amount for i in items), _ZERO)
    inputs["monthly_pay"] = terms.monthly_pay
    if terms.deadline is not None and terms.deadline.hourly_elements:
        inputs["hourly_pay_elements"] = terms.hourly_pay_elements or _ZERO
    status, reason = _found(account, sound, terms, faults)
    amount = None if faults and not items else total
    decision = _decision(terms, status, reason, inputs, amount)
    return LeaveSettlement(
        account=_settled_but(account, faults),
        decision=decision,
        items=tuple(items),
        entries=tuple(entries),
        inps_base=total if treatment.inps else _ZERO,
        tfr_base=tfr_base,
        irpef_base=total if treatment.irpef else _ZERO,
        issues=bucket_issues(faults, residuals, decision.capability)
        + reduction_cashout_notice(
            sound.get(LeaveBucket.WORKING_TIME_REDUCTION, _ZERO)
        ),
    )
