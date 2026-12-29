"""The run a computed TFR settlement of a competence year is stated in.

The settlement the engine computes takes the TFR accrued so far, so it
belongs to the last payment of the plan: a run paid after it would add a
quota the final settlement leaves out.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from italian_payroll_engine.year.coverage.services import split_covered

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan
    from italian_payroll_engine.year.coverage.models import UncoveredRun
    from italian_payroll_engine.year.payment.services import PlannedPayment

__all__ = ["covered_payments"]

_FEATURE = "tax_year"


def covered_payments(
    ccnl: CCNL, planned: tuple[PlannedPayment, ...], plan: CompetenceYearPlan
) -> tuple[tuple[PlannedPayment, ...], tuple[UncoveredRun, ...]]:
    """Return the payments the bundle covers and the runs set aside.

    Returns:
        :func:`~italian_payroll_engine.year.coverage.services.split_covered`, once
        :func:`_check_settlement_last` accepts the covered payments.
    """
    payments, uncovered = split_covered(ccnl, planned)
    _check_settlement_last(plan, payments)
    return payments, uncovered


def _check_settlement_last(
    plan: CompetenceYearPlan, payments: tuple[PlannedPayment, ...]
) -> None:
    """Refuse a computed TFR settlement before the last payment of the plan.

    The settlement the engine computes takes the TFR accrued so far; a run
    paid after it (the thirteenth paid on the same day after the ordinary
    run, ties in run order) still adds a quota, which the final settlement
    would leave out.  A settlement with a stated amount is the caller's.

    Raises:
        InvalidInputError: When a ``TerminationTFREvent`` without an amount
            is in a run that another run of the plan is paid after.
    """
    ordered = sorted(
        payments, key=lambda p: (p.payment.payment_date, p.payment.run_id.order_key)
    )
    for planned in ordered[:-1]:
        events = plan.facts_for(planned.run).events
        if any(isinstance(e, TerminationTFREvent) and e.amount is None for e in events):
            last = ordered[-1].payment
            msg = (
                f"TerminationTFREvent in run '{planned.payment.run_id}': run "
                f"'{last.run_id}' is paid after it ({last.payment_date}) and adds "
                "a TFR quota the settlement would leave out; state the settlement "
                f"in run '{last.run_id}'"
            )
            raise InvalidInputError(
                msg, field="CompetenceYearPlan.periods", feature=_FEATURE
            )
