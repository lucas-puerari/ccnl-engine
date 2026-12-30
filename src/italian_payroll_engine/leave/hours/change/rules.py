"""What a day of ferie is worth in a month whose pay changes inside it.

The leave left is paid at the pay in force at the end of the month, with two
exceptions for the ferie, the leave counted in days:

* after a lower pay, days whose hours of accrual are not known keep the mean
  pay of the month.  Leave matured at full time that the worker could not take
  then is not paid less after a move to part time (Court of Justice, C-486/08
  and C-415/12); neither ruling decides the indemnity at the end.  Days whose
  hours are known apply their hours factor to the pay floor measured at
  closing hours (:mod:`~italian_payroll_engine.leave.hours.services`);
* days taken beyond the accrual are withheld at the lowest pay of the month:
  the employer recovers no more than it paid.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.leave.balance.models import LeaveAccount

__all__ = ["ferie_share"]


def ferie_share(
    account: LeaveAccount, closing: Decimal, mean: Decimal, stretches: list[Decimal]
) -> dict[LeaveBucket, Decimal]:
    """Return what a day of the ferie left is worth in days of ``closing``.

    Args:
        account: The leave the run settles.
        closing: Monthly pay in force at the end of the month.
        mean: Monthly pay the month pays.
        stretches: Monthly pay of each stretch, none without a change.

    Returns:
        The share of the ferie, nothing when a day is worth the pay in force.
    """
    if not stretches:
        return {}
    left = sum(
        b.residual_twelfths
        for b in account.unsettled()
        if b.bucket is LeaveBucket.FERIE
    )
    worth = max(closing, mean) if left >= 0 else min(stretches)
    return {} if worth == closing else {LeaveBucket.FERIE: worth / closing}
