"""The premiums of the shifts of a year in the tredicesima.

Informatica Unimatica art. 114: "Le maggiorazioni per lavori a turno, salvo i casi in
cui le stesse siano state corrisposte per prestazioni occasionali, verranno computate
sui vari istituti contrattuali come segue: 13ma mensilità o gratifica natalizia: in
base alla media maturata nell'anno".  The average is of what the worker was paid, not
of a cycle: only who holds the payslips of the year knows it, so the caller states it
as ``PeriodFacts.thirteenth_shift_average``.  The run pays of it the twelfths it pays
of the tredicesima.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.errors import InvalidInputError
from ccnl_engine.variable_pay.commission.rules import with_commission

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "SHIFT_PREMIUMS",
    "holds_shift_premiums",
    "thirteenth_shift_average",
    "with_shift_average",
]

#: Code of the allowance that carries the average of the premiums of the shifts.
SHIFT_PREMIUMS = "shift_premium_average"
_DESCRIPTION = "average shift premiums of the year (tredicesima)"
_THIRTEENTH = "thirteenth"
_ZERO = Decimal(0)


def holds_shift_premiums(ccnl: CCNL) -> bool:
    """Return whether the tredicesima of the CCNL holds the shift premiums.

    Returns:
        ``True`` with the clause on their average of the year.
    """
    work = ccnl.work_rules
    return work is not None and work.thirteenth_shift_premiums is not None


def thirteenth_shift_average(
    ccnl: CCNL, request: PeriodCalculationRequest, kind: str
) -> Decimal:
    """Return the average shift premiums of a whole extra month.

    Args:
        ccnl: The CCNL of the run.
        request: The request of the run, with the average when stated.
        kind: Kind of the extra month, or of the run.

    Returns:
        The stated average in the tredicesima; zero in another month and when
        it is not stated.

    Raises:
        InvalidInputError: When an average is stated and the CCNL has no such
            clause.
    """
    average = request.thirteenth_shift_average
    if average is None:
        return _ZERO
    if not holds_shift_premiums(ccnl):
        msg = (
            f"{ccnl.meta.ccnl_id} has no clause that puts the average premium of the "
            "shifts in the tredicesima"
        )
        raise InvalidInputError(
            msg, field="PeriodFacts.thirteenth_shift_average", feature="extra_month"
        )
    return average if kind == _THIRTEENTH else _ZERO


def with_shift_average(chain: MonthlyPayChain, amount: Decimal) -> MonthlyPayChain:
    """Return ``chain`` paying the average shift premiums as an allowance.

    Returns:
        ``chain`` itself for a zero amount.
    """
    return with_commission(chain, amount, SHIFT_PREMIUMS, _DESCRIPTION)
