"""Checks on payment order and deductions upstream of net pay."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.errors import InvalidInputError, OutOfScopeError
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import LeaveSettlementItem
from italian_payroll_engine.pay_item.services import _sum_ledger
from italian_payroll_engine.reconciliation.types import RunFacts
from italian_payroll_engine.run.models import run_identifier

if TYPE_CHECKING:
    from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.sector.models import YearRules

__all__ = [
    "check_absences_within_pay",
    "check_excess_leave_within_pay",
    "resolve_payment",
    "run_facts",
]

_ZERO = Decimal(0)
_FEATURE = "absence"


def resolve_payment(request: PeriodCalculationRequest) -> PaymentId:
    """Return the payment the run closes and raise if it cannot close next.

    A run already closed in the opening state, before a closed run of its
    competence year, or whose payment cannot close in the tax year of the
    opening state raises
    :class:`~italian_payroll_engine.errors.InvalidInputError`.

    Returns:
        The payment of this period: its run and payment date.
    """
    run_id = run_identifier(
        request.run, request.period_id.year, request.period_id.month
    )
    payment = PaymentId(run_id=run_id, payment_date=request.payment_date)
    request.opening_state.check_next(payment)
    return payment


def check_absences_within_pay(
    entries: tuple[LedgerEntry, ...],
    period_pay: Decimal,
    *,
    with_sickness: bool = False,
) -> None:
    """Reject unpaid absences that deduct more than the pay of the run.

    Args:
        entries: Ledger entries of the events of the run.
        period_pay: Contractual pay of the run the absences are deducted
            from.
        with_sickness: Whether the run deducts sick days at the CCNL daily
            quota besides an unpaid absence at the caller's rate.

    Raises:
        InvalidInputError: When the EMPLOYEE_DEDUCTIONS of ``entries``
            exceed ``period_pay`` and only the caller's absences deduct.
        OutOfScopeError: When they exceed it with sick days: the two
            quotas do not count the days of the month on one rule, and no
            rule says which deduction gives way.
    """
    deducted = _sum_ledger(entries, AccountKind.EMPLOYEE_DEDUCTIONS)
    if deducted <= period_pay:
        return
    if with_sickness:
        msg = (
            f"sick days and unpaid absences deduct {deducted}, more than the "
            f"pay of the run ({period_pay}): the sick days are deducted at the "
            "CCNL daily quota and the absences at the hourly rate given"
        )
        raise OutOfScopeError(
            msg,
            reason="sickness_with_unpaid_absence",
            feature=_FEATURE,
            remediation="compute the deductions of this month manually",
        )
    msg = (
        f"unpaid absences deduct {deducted}, more than the pay of the "
        f"run ({period_pay}): check the absence hours and hourly rate; a month "
        "without any work or pay needs no rate, state AbsenceEvent.no_pay_due "
        "and leave hourly_rate out"
    )
    raise InvalidInputError(msg, feature=_FEATURE)


def check_excess_leave_within_pay(
    items: tuple[PayItem, ...], period_pay: Decimal
) -> None:
    """Reject ferie taken in excess withheld for more than the pay of the run.

    Args:
        items: Pay items of the run.
        period_pay: Pay of the run subject to INPS, the withholding taken off.

    Raises:
        OutOfScopeError: When the pay left is negative: collecting the rest
            from the worker, or from the TFR, is not modelled.
    """
    withheld = sum(
        (
            -i.amount
            for i in items
            if isinstance(i, LeaveSettlementItem) and i.amount < _ZERO
        ),
        _ZERO,
    )
    if not withheld or period_pay >= _ZERO:
        return
    msg = (
        f"the ferie taken in excess withheld ({withheld}) are more than the pay "
        f"of the run by {-period_pay}: collecting the rest is not modelled"
    )
    raise OutOfScopeError(
        msg,
        reason="negative_net",
        feature="net_pay",
        remediation=(
            "agree with the worker how the uncovered amount is settled, or state "
            "EmploymentPeriod.recover_excess_ferie False to waive it"
        ),
    )


def run_facts(
    request: PeriodCalculationRequest,
    year_rules: YearRules,
    *,
    ivs_ceiling_applies: bool,
    pdr_cap: Decimal,
    accruals: tuple[ExtraMonthAccrual, ...],
    projected_taxable: Decimal | None,
    withholding_agent: bool,
) -> RunFacts:
    """Return the facts of the run the reconciliation invariants need.

    Returns:
        The employment, the massimale when it applies, the PdR limit, the
        ratei paid on the run, the taxable income its IRPEF used and
        whether the employer withholds tax.
    """
    inps = year_rules.inps
    ceiling = inps.ceiling if inps is not None and ivs_ceiling_applies else None
    return RunFacts(
        employment_period=request.employment_period,
        ivs_ceiling=ceiling,
        pdr_cap=pdr_cap,
        accruals=accruals,
        projected_taxable=projected_taxable,
        withholding_agent=withholding_agent,
    )
