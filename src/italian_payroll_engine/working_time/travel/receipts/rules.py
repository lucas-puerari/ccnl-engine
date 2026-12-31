"""Price the capped receipts or special flat allowance of a mission."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from italian_payroll_engine.working_time.travel.receipts.models import (
        MissionExpenses,
    )

_ZERO = Decimal(0)


def meal_daily(event: TravelAllowanceEvent, rule: MissionExpenses) -> Decimal:
    """Apply the cap to approved meal receipts, without paying a flat amount.

    Returns:
        The documented cost capped by the duration of the entire mission.

    Raises:
        InvalidInputError: When the mission duration is missing.
    """
    hours = event.mission_hours
    if hours is None:
        msg = "state mission_hours to choose the documented meal cap"
        raise InvalidInputError(
            msg, field="TravelAllowanceEvent.mission_hours", feature="travel_allowance"
        )
    receipts = present(event.eligible_meal_expenses)
    cap = next((band.italy for band in rule.meal_caps if band.holds(hours)), None)
    return _ZERO if cap is None else min(receipts, cap.value_at(event.event_date))
