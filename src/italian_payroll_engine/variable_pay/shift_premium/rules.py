"""The premiums of the regular shifts in the institutes paid on the normal pay.

Informatica Unimatica art. 115 counts in the "normale retribuzione" the
"maggiorazioni per prestazioni non occasionali in turni di 8 ore consecutive", and
art. 114 the premiums of the shifts "sui vari istituti contrattuali", in the
tredicesima "in base alla media maturata nell'anno".  The average is of what the
worker was paid, not of a cycle: only who holds the payslips knows it, so the caller
states it once, as ``PeriodFacts.shift_premium_average``.  The tredicesima, its ratei,
the sickness, the injury, the maternity, the notice, the holidays on a Sunday and the
residual leave hold it; the days of ferie taken are paid the shifts they had.  It is
in the TFR as the premiums are: out of it where the CCNL leaves them out (Unionchimica
art. 63).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.commission.rules import with_commission

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "SHIFT_PREMIUMS",
    "extra_month_supplementary_average",
    "holds_shift_premiums",
    "monthly_shift_average",
    "monthly_supplementary_average",
    "shift_average_outside_tfr",
    "thirteenth_presence_average",
    "thirteenth_shift_average",
    "with_shift_average",
]

#: Code of the allowance that carries the average of the premiums of the shifts.
SHIFT_PREMIUMS = "shift_premium_average"
_DESCRIPTION = "average shift premiums of the year (tredicesima)"
_THIRTEENTH = "thirteenth"
_ZERO = Decimal(0)


def holds_shift_premiums(ccnl: CCNL) -> bool:
    """Return whether the normal pay of the CCNL holds the shift premiums.

    Returns:
        ``True`` with the clause on the premiums of the regular shifts.
    """
    work = ccnl.work_rules
    return work is not None and work.regular_shift_premiums is not None


def _stated_average(
    ccnl: CCNL, average: Decimal | None, clause: str, field: str
) -> Decimal:
    """Validate a caller-stated average against the agreement's clause.

    Returns:
        The average, or zero when absent.

    Raises:
        InvalidInputError: When stated for an agreement without the clause.
    """
    if average is None:
        return _ZERO
    rules = ccnl.work_rules
    if rules is None or getattr(rules, clause) is None:
        if field == "thirteenth_presence_average":
            message = "no clause puts daily presence allowances in the thirteenth"
        elif field == "shift_premium_average":
            message = (
                f"{ccnl.meta.ccnl_id} has no clause that puts the average premium of "
                "the shifts in the tredicesima and the other institutes"
            )
        else:
            message = f"{ccnl.meta.ccnl_id} has no clause for {field}"
        raise InvalidInputError(
            message,
            field=f"PeriodFacts.{field}",
            feature="extra_month",
        )
    return average


def monthly_supplementary_average(
    ccnl: CCNL, request: PeriodCalculationRequest
) -> Decimal:
    """Return the monthly plain supplementary pay settled in institutes later.

    Returns:
        The stated average, or zero when absent.
    """
    return _stated_average(
        ccnl,
        request.supplementary_average,
        "deferred_supplementary_work",
        "supplementary_average",
    )


def extra_month_supplementary_average(
    ccnl: CCNL, request: PeriodCalculationRequest, kind: str
) -> Decimal:
    """Return the whole deferred average in either extra month, else zero.

    Returns:
        The average only for thirteenth and fourteenth.
    """
    average = monthly_supplementary_average(ccnl, request)
    return average if kind in {_THIRTEENTH, "fourteenth"} else _ZERO


def monthly_shift_average(ccnl: CCNL, request: PeriodCalculationRequest) -> Decimal:
    """Return the monthly shift premiums an institute of the run pays.

    Returns:
        The stated average, zero when it is not stated.

    """
    return _stated_average(
        ccnl,
        request.shift_premium_average,
        "regular_shift_premiums",
        "shift_premium_average",
    )


def thirteenth_shift_average(
    ccnl: CCNL, request: PeriodCalculationRequest, kind: str
) -> Decimal:
    """Return the average shift premiums of a whole extra month.

    Args:
        ccnl: The CCNL of the run.
        request: The request of the run, with the average when stated.
        kind: Kind of the extra month, or of the run.

    Returns:
        :func:`monthly_shift_average` in the tredicesima, of which the run pays
        its twelfths; zero in another month.
    """
    average = monthly_shift_average(ccnl, request)
    return average if kind == _THIRTEENTH else _ZERO


def thirteenth_presence_average(
    ccnl: CCNL, request: PeriodCalculationRequest, kind: str
) -> Decimal:
    """Return the stated yearly average of actual daily GPG allowances.

    Returns:
        The average for the thirteenth only; zero in another run or when
        unstated. A stated amount without the signed clause is rejected.

    """
    average = _stated_average(
        ccnl,
        request.thirteenth_presence_average,
        "thirteenth_presence_allowances",
        "thirteenth_presence_average",
    )
    return average if kind == _THIRTEENTH else _ZERO


def _in_tfr(ccnl: CCNL) -> bool:
    """Return whether the TFR of the CCNL holds the premiums of the shifts.

    Returns:
        ``False`` when its rule on the supplements leaves the premiums out.
    """
    work = ccnl.work_rules
    rule = None if work is None else work.supplement_tfr
    return rule is None or rule.premiums != "excluded"


def shift_average_outside_tfr(ccnl: CCNL, request: PeriodCalculationRequest) -> Decimal:
    """Return the monthly shift premiums an institute holds and the TFR does not.

    Returns:
        :func:`monthly_shift_average` where the CCNL leaves the premiums out of the
        TFR, else zero.
    """
    average = monthly_shift_average(ccnl, request)
    return _ZERO if _in_tfr(ccnl) else average


def with_shift_average(
    chain: MonthlyPayChain, amount: Decimal, ccnl: CCNL
) -> MonthlyPayChain:
    """Return ``chain`` paying the average shift premiums as an allowance.

    Returns:
        ``chain`` itself for a zero amount; out of the TFR with the premiums.
    """
    return with_commission(
        chain, amount, SHIFT_PREMIUMS, _DESCRIPTION, tfr=_in_tfr(ccnl)
    )
