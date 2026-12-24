"""Notice of the pay some workers have in place of the trasferta."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.decision.models import CalculationIssue, CalculationStatus, IssueCause

if TYPE_CHECKING:
    from ccnl_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from ccnl_engine.variable_pay.travel.terms import TravelTerms

__all__ = ["TRAVEL_PAY_REPLACED", "replaced_pay"]

#: Notice of workers paid something else in place of the trasferta.
TRAVEL_PAY_REPLACED = "travel_allowance_replaced"


def replaced_pay(
    event: TravelAllowanceEvent, terms: TravelTerms | None
) -> tuple[CalculationIssue, ...]:
    """Return the notice of the workers the CCNL leaves out of the trasferta.

    Returns:
        A notice that does not block, for a worker who holds the role or
        whose roles are not stated; none for the others, nor for an event
        with its own amount.
    """
    rules = None if terms is None else terms.resolved(event.event_date)
    replaced = None if rules is None else rules.replaced
    if terms is None or replaced is None or event.daily_amount is not None:
        return ()
    if terms.roles is not None and replaced.role not in terms.roles:
        return ()
    return (
        CalculationIssue(
            code=TRAVEL_PAY_REPLACED,
            capability="travel_allowance",
            message=(
                f"the trasferta of the CCNL is not for {replaced.work} (role "
                f"{replaced.role!r} in Employment.roles), who are paid instead "
                f"{replaced.pay}. The run does not compute that pay and shows "
                "the trasferta of the event: for such a worker state the pay as an "
                "individual element and leave the event out"
            ),
            status=CalculationStatus.PROVISIONAL,
            source=replaced.provenance.location,
            cause=IssueCause.CONDITION,
            blocks=False,
        ),
    )
