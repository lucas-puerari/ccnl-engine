"""Checks of a period calculation that reject what no payslip can carry.

The run must be able to close next in its competence year and its
payment in its tax year.  Unpaid absences are
validated against the pay of the run before the run is computed.  IRPEF
and surtax are withheld only up to the pay left, the rest carried to the
next runs; a run whose other deductions (contributions, substitute tax,
recovery installments) still exceed its pay, for example the INPS share
of a large fringe benefit on a part-time salary, is rejected after it.
Both are caller-facing errors, raised before the reconciliation
invariants, whose violations are engine errors.
"""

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
    from italian_payroll_engine.extra_month.models import ExtraMonthAccrual
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.sector.models import YearRules

__all__ = [
    "check_absences_within_pay",
    "check_excess_leave_within_pay",
    "check_net_covered",
    "resolve_payment",
    "run_facts",
]

_ZERO = Decimal(0)
_FEATURE = "absence"
#: Deductions no cap limits to the pay of the run, as the message names them.
_UNCAPPED = {
    AccountKind.EMPLOYEE_CONTRIBUTIONS: "employee contributions",
    AccountKind.BILATERAL_FUND_EMPLOYEE: "contractual funds",
    AccountKind.PENSION_FUND_EMPLOYEE: "pension fund",
    AccountKind.SUBSTITUTE_TAX: "substitute tax",
    AccountKind.SEPARATE_TAX: "separate tax",
    AccountKind.CREDIT_RECOVERIES: "recovery installments",
    AccountKind.PERSONAL_WITHHOLDINGS: "personal withholdings",
}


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


def _deductions(result: PeriodResult) -> str:
    """Name the deductions of the run other than IRPEF and surtax.

    Returns:
        Each with its amount, and the benefits in kind whose contributions
        the cash pay has to cover.
    """
    entries = result.ledger_entries
    amounts = {n: _sum_ledger(entries, a) for a, n in _UNCAPPED.items()}
    named = ", ".join(f"{n} {v}" for n, v in amounts.items() if v > _ZERO)
    kind = _sum_ledger(entries, AccountKind.NON_CASH_BENEFITS)
    if kind <= _ZERO:
        return named
    return f"{named}, those due on the benefits in kind of {kind} included"


def check_net_covered(result: PeriodResult) -> None:
    """Reject a run whose pay does not cover its deductions.

    IRPEF and surtax are already capped at the pay left and carried, so a
    negative net comes from the other deductions of the run: the employee
    INPS share, which the employer withholds "sulla retribuzione
    corrisposta al lavoratore stesso alla scadenza del periodo di paga cui
    il contributo si riferisce" (L. 218/1952 art. 19), a substitute tax or
    a recovery installment.  The message names those of the run and what the
    worker still owes.  Carrying it to a later payslip, or collecting it from
    the worker, is not modelled.

    Raises:
        OutOfScopeError: When the net pay is negative, with reason
            ``negative_net``.
    """
    if result.period_net >= _ZERO:
        return
    absences = (
        f" after unpaid absences of {result.unpaid_absence_deduction}"
        if result.unpaid_absence_deduction > _ZERO
        else ""
    )
    msg = (
        f"the net pay of the run is {result.period_net}{absences}: the "
        f"deductions other than IRPEF and surtax ({_deductions(result)}) exceed "
        f"the pay of the run; the worker still owes {-result.period_net}, and "
        "carrying it to a later payslip is not modelled"
    )
    raise OutOfScopeError(
        msg,
        reason="negative_net",
        feature="net_pay",
        remediation=(
            "compute the deductions of this payslip manually and agree with "
            "the worker how the uncovered amount is settled"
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
