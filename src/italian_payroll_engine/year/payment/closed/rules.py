"""The runs an opening state closed, checked against a preview of the plan.

A run is paid once: a plan that moves the payment of a run its opening state
closed is refused by the calculation (:func:`~italian_payroll_engine.year.payment.
services.tax_year_payments`), and the preview refuses it the same way.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.year.payment.services import PlannedPayment

__all__ = ["check_closed_payments"]


def check_closed_payments(
    payments: Iterable[PlannedPayment], opening: PeriodState
) -> None:
    """Refuse a planned payment of a run ``opening`` closed with another one.

    The check the calculation makes on each tax year, made on the whole
    plan.  A run closed in a tax year before the one of ``opening`` cannot
    be compared: the state no longer lists its payment, and the calculation
    does not compute it again.

    Raises:
        InvalidInputError: When a run is closed in ``opening`` with another
            payment: paid on another date, or in another tax year.
    """
    closed = {p.run_id: p for p in opening.cash.payments}
    settled = set(opening.accrual.competence_runs)
    for planned in payments:
        payment = planned.payment
        if payment.run_id not in settled or closed.get(payment.run_id) == payment:
            continue
        if opening.tax_year is not None and payment.tax_year < opening.tax_year:
            continue
        msg = (
            f"run '{payment.run_id}' is already closed with another "
            f"payment than '{payment}': a run is paid once"
        )
        raise InvalidInputError(msg, feature="accrual_state")
