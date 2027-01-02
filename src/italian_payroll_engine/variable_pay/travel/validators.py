"""The checks of a trasferta event on facts that depend on one another."""

from __future__ import annotations

from typing import TYPE_CHECKING, get_args

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import require_choice, require_code
from italian_payroll_engine.working_time.travel.relocation.models import (
    RelocationScope,
)

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent

__all__ = ["check_mission_payment", "check_relocation", "check_trips"]


def check_trips(event: TravelAllowanceEvent) -> None:
    """Reject an agreed pay of the trips without the trasferta it holds.

    Raises:
        InvalidInputError: When ``daily_amount`` is missing.
    """
    if event.trip_pay is not None and event.daily_amount is None:
        msg = "the agreed pay of the trips needs the flat trasferta it holds"
        raise InvalidInputError(
            msg, field="TravelAllowanceEvent.daily_amount", feature="travel_allowance"
        )


def check_mission_payment(event: TravelAllowanceEvent) -> None:
    """Reject incompatible payment modes for the same mission event.

    Raises:
        InvalidInputError: When the caller states competing payment modes.
    """
    if event.hourly_service is not None:
        require_code(
            event.hourly_service,
            "TravelAllowanceEvent.hourly_service",
            feature="travel_allowance",
        )
    modes = (
        event.special_mission,
        event.eligible_meal_expenses is not None,
        event.hourly_service is not None,
        event.daily_amount is not None
        or event.mileage_reimbursement is not None
        or event.documented_refund is not None,
    )
    if sum(modes) > 1:
        msg = "state a special mission, meal receipts or a separate payment, not both"
        raise InvalidInputError(
            msg, field="TravelAllowanceEvent", feature="travel_allowance"
        )


def check_relocation(event: TravelAllowanceEvent) -> None:
    """Reject the facts of a transfer on a trasferta, or an unknown distance.

    Raises:
        InvalidInputError: When the event is not a transfer and states one.
    """
    name, feature = "TravelAllowanceEvent", "travel_allowance"
    if event.relocation_scope is not None:
        require_choice(
            event.relocation_scope,
            get_args(RelocationScope),
            f"{name}.relocation_scope",
            feature=feature,
        )
    if not event.relocation and (
        event.dependants
        or event.dependent_children
        or event.relocation_exempt_used
        or event.relocation_scope
    ):
        msg = "the family and the used exemption are facts of a transfer"
        raise InvalidInputError(msg, field=f"{name}.relocation", feature=feature)
