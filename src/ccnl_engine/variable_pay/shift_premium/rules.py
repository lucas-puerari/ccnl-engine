"""The premiums of the regular shifts in the institutes paid on the normal pay.

Informatica Unimatica art. 115 counts in the "normale retribuzione" the
"maggiorazioni per prestazioni non occasionali in turni di 8 ore consecutive", and
art. 114 the premiums of the shifts "sui vari istituti contrattuali", in the
tredicesima "in base alla media maturata nell'anno".  The average is of what the
worker was paid, not of a cycle: only who holds the payslips knows it, so the caller
states it once, as ``PeriodFacts.shift_premium_average``.  The tredicesima, its ratei,
the sickness, the injury, the maternity, the notice, the holidays on a Sunday and the
residual leave hold it; the days of ferie taken are paid the shifts they had.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.errors import InvalidInputError
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.variable_pay.commission.rules import absent_share, with_commission

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "SHIFT_PREMIUMS",
    "absence_shift_tfr",
    "holds_shift_premiums",
    "monthly_shift_average",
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


def monthly_shift_average(ccnl: CCNL, request: PeriodCalculationRequest) -> Decimal:
    """Return the monthly shift premiums an institute of the run pays.

    Returns:
        The stated average, zero when it is not stated.

    Raises:
        InvalidInputError: When an average is stated and the CCNL has no such
            clause.
    """
    average = request.shift_premium_average
    if average is None:
        return _ZERO
    if not holds_shift_premiums(ccnl):
        msg = (
            f"{ccnl.meta.ccnl_id} has no clause that puts the average premium of the "
            "shifts in the tredicesima and the other institutes"
        )
        raise InvalidInputError(
            msg, field="PeriodFacts.shift_premium_average", feature="extra_month"
        )
    return average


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


def absence_shift_tfr(
    ccnl: CCNL, request: PeriodCalculationRequest, competence: date
) -> Decimal:
    """Return the shift premiums an absence keeps in the TFR base of the month.

    Art. 2120 c. 3 c.c. puts in the base of a sickness, an injury or a maternity
    leave the pay due "in caso di normale svolgimento del rapporto di lavoro": the
    month keeps its whole pay there, and with it the average of the days away,
    whoever pays them and at whatever rate.

    Returns:
        The average for each day away over 26, rounded.
    """
    average = monthly_shift_average(ccnl, request)
    return money(average * absent_share(request, competence)) if average else _ZERO


def with_shift_average(chain: MonthlyPayChain, amount: Decimal) -> MonthlyPayChain:
    """Return ``chain`` paying the average shift premiums as an allowance.

    Returns:
        ``chain`` itself for a zero amount.
    """
    return with_commission(chain, amount, SHIFT_PREMIUMS, _DESCRIPTION)
