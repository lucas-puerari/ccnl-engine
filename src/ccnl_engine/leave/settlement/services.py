"""Indemnity for the leave left at the end of the employment.

D.Lgs. 66/2003 art. 10 c. 2 forbids paying the four weeks of ferie in place
of the time off "salvo il caso di risoluzione del rapporto di lavoro": the
run that closes the employment pays every residual of the account, at the
basis of the CCNL (:class:`~ccnl_engine.leave.models.LeaveTermination`),
as a ``leave_settlement_item`` (ordinary IRPEF, INPS and TFR base, policy
``it/leave/settlement``) and settles the balances: a later run pays nothing.

The ``termination_residual_leave`` decision of a closing run is final on
exact balances, provisional on an estimate, and incomplete, with nothing paid,
when the CCNL accrues no leave or gives no indemnity basis, the
imported balances miss the previous provider's leave, or a bucket was taken
beyond its accrual.  Where the CCNL lets the employer withhold the ferie
taken in excess (``LeaveTermination.excess_recovery``), the caller states the
choice (``EmploymentPeriod.recover_excess_ferie``): withheld, a negative item
at the same day of pay; not withheld, nothing; not stated, incomplete.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.element.indemnity import in_tfr
from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.leave.settlement.decision import settlement_decision as _decision
from ccnl_engine.leave.settlement.models import (
    PERMIT_DEADLINE,
    TERMINATION_RESIDUAL_LEAVE,
    LeaveSettlement,
    SettlementTerms,
)
from ccnl_engine.leave.settlement.rules import (
    EXCESS_NOT_STATED,
    basis_of,
    excess_reason,
    quota_of,
    unvalued,
)
from ccnl_engine.ledger.models import AccountKind, LedgerEntry
from ccnl_engine.pay_item.facade import LeaveSettlementItem, PayItem
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.pay_item.services import (
    _make_entry,
    _require_resolution,
    _treatment_from_resolution,
)

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ccnl_engine.leave.balance.models import LeaveAccount
    from ccnl_engine.leave.models import LeaveRules
    from ccnl_engine.leave.types import LeaveBucket

__all__ = ["LEAVE_HISTORY_UNKNOWN", "settle_leave"]

_KIND = "leave_settlement_item"
_ZERO = Decimal(0)
_TWELVE = Decimal(12)
_ONE = Decimal(1)


#: Issue of a closing run whose imported balances miss the leave.
LEAVE_HISTORY_UNKNOWN = CalculationIssue(
    code="leave_history_unknown",
    message=(
        "the opening balances were imported without the leave balances of the "
        "previous provider: the residual leave of the employment is not known "
        "and is not paid; state OpeningBalances.leave_balances"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="leave_balances",
    capability=TERMINATION_RESIDUAL_LEAVE,
)


HOURLY_ELEMENTS_UNKNOWN = CalculationIssue(
    code="missing_fact",
    message="state hourly_pay_elements (zero if none) to value the expiring permits",
    status=CalculationStatus.INCOMPLETE,
    fact="hourly_pay_elements",
    capability=PERMIT_DEADLINE,
)


#: Issue of ferie taken in excess the employer may, but need not, withhold.
EXCESS_RECOVERY_UNKNOWN = CalculationIssue(
    code="missing_fact",
    message=(
        "the ferie taken exceed those accrued and the CCNL lets the employer "
        "withhold the days in excess at the end of the employment: state "
        "EmploymentPeriod.recover_excess_ferie; nothing is settled"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="recover_excess_ferie",
    capability=TERMINATION_RESIDUAL_LEAVE,
)


def _residuals(account: LeaveAccount) -> dict[LeaveBucket, Decimal]:
    """Return the residual twelfths of each bucket not yet settled.

    Returns:
        Bucket to the sum of the residual twelfths of its balances.
    """
    residuals: dict[LeaveBucket, Decimal] = {}
    for balance in account.unsettled():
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
    """Return why the residual cannot be paid, ``None`` when it can.

    Returns:
        The reason code of an incomplete decision.
    """
    if rules is None or not rules.buckets:
        return "leave_accrual_not_modelled"
    basis = basis_of(rules, terms)
    if basis is None:
        return "termination_basis_not_sourced"
    if not account.known:
        return LEAVE_HISTORY_UNKNOWN.code
    excess = excess_reason(basis, residuals, terms)
    if excess is not None:
        return excess
    if (
        terms.deadline is not None
        and terms.deadline.hourly_elements
        and terms.hourly_pay_elements is None
        and any(value > _ZERO for value in residuals.values())
    ):
        return HOURLY_ELEMENTS_UNKNOWN.code
    return unvalued(basis, rules, residuals, terms)


def _issues(reason: str | None) -> tuple[CalculationIssue, ...]:
    """Return the missing-fact issue, if one caused the blocked settlement.

    Returns:
        The known issue for the reason, or no issue for other reasons.
    """
    if reason == LEAVE_HISTORY_UNKNOWN.code:
        return (LEAVE_HISTORY_UNKNOWN,)
    if reason == HOURLY_ELEMENTS_UNKNOWN.code:
        return (HOURLY_ELEMENTS_UNKNOWN,)
    if reason == EXCESS_NOT_STATED:
        return (EXCESS_RECOVERY_UNKNOWN,)
    return ()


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
    divisor, pay = quota_of(bucket, rules, terms)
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


def _reason(
    residuals: Iterable[Decimal], *, exact: bool, paid: bool, recovered: bool | None
) -> str:
    """Return the reason of a settlement that ran.

    Returns:
        ``residual_leave_estimated`` when inexact, ``excess_leave_recovered``
        or ``excess_leave_waived`` with ferie in excess, else paid or nothing.
    """
    if not exact:
        return "residual_leave_estimated"
    if any(value < _ZERO for value in residuals):
        return "excess_leave_recovered" if recovered else "excess_leave_waived"
    return "residual_leave_paid" if paid else "no_residual_leave"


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


def settle_leave(account: LeaveAccount, terms: SettlementTerms) -> LeaveSettlement:
    """Pay the residual leave of ``account`` on the run that closes the employment.

    Returns:
        The items, entries and bases with the account settled, or nothing paid.
    """
    rules = terms.leave.rules
    residuals = _residuals(account)
    inputs: dict[str, Decimal | str] = {
        f"{bucket}_residual": value / _TWELVE for bucket, value in residuals.items()
    }
    reason = _blocking_reason(rules, account, residuals, terms)
    if reason is not None or rules is None:
        return LeaveSettlement(
            account=account,
            decision=_decision(
                terms, CalculationStatus.INCOMPLETE, str(reason), inputs, None
            ),
            issues=_issues(reason),
        )
    resolution = _require_resolution(terms.resolver, _KIND, terms.context)
    treatment = _treatment_from_resolution(resolution)
    items: list[PayItem] = []
    entries: list[LedgerEntry] = []
    tfr_base = _ZERO
    for bucket, twelfths in _settled(residuals, terms).items():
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
    exact = all(b.exact for b in account.unsettled())
    return LeaveSettlement(
        account=account.settled(),
        decision=_decision(
            terms,
            CalculationStatus.FINAL if exact else CalculationStatus.PROVISIONAL,
            _reason(
                residuals.values(),
                exact=exact,
                paid=bool(items),
                recovered=terms.recover_excess,
            ),
            inputs,
            total,
        ),
        items=tuple(items),
        entries=tuple(entries),
        inps_base=total if treatment.inps else _ZERO,
        tfr_base=tfr_base,
        irpef_base=total if treatment.irpef else _ZERO,
    )
