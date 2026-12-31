"""Validate the competence order of a complete annual payment plan."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.year.payment.services import PlannedPayment


def validate_competence_order(
    payments: tuple[PlannedPayment, ...], opening: PeriodState, path: str
) -> None:
    """Reject payments that would close an earlier month after a later one.

    Equal dates use run order; runs of the same competence month may be paid
    separately. Previously closed runs are compared with every pending run.

    Raises:
        InvalidInputError: When the complete payment sequence reverses months.
    """
    settled = set(opening.accrual.competence_runs)
    ordered = sorted(
        (p for p in payments if p.payment.run_id not in settled),
        key=lambda p: (p.payment.payment_date, p.payment.run_id.order_key),
    )
    last = max(((r.year, r.month) for r in settled), default=None)
    for planned in ordered:
        run = planned.payment.run_id
        month = (run.year, run.month)
        if last is not None and month < last:
            msg = (
                f"payment '{planned.payment}' closes competence month {month} "
                f"after month {last}; annual plans require competence order"
            )
            raise InvalidInputError(msg, field=path, feature="accrual_state")
        last = month
