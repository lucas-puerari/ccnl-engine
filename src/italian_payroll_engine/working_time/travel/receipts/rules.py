"""Price the capped receipts or special flat allowance of a mission."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from italian_payroll_engine.working_time.travel.receipts.models import (
        MissionExpenses,
        MissionLimit,
    )

_ZERO = Decimal(0)


def paid_mission_days(event: TravelAllowanceEvent, limit: MissionLimit) -> int:
    """Apply a continuous-stay limit to days at the same mission location.

    Returns:
        The number of payable days, leaving unrelated refunds and transfers alone.

    Raises:
        InvalidInputError: When a long mission has no continuous day number,
            or a mileage lump sum must be split at the limit.
    """
    if event.documented_refund is not None or event.relocation or event.not_travelled:
        return event.days
    day = event.mission_day
    if day is None:
        if event.mission_over_two_months:
            msg = "state mission_day for the first day of this continuous stay"
            raise InvalidInputError(
                msg,
                field="TravelAllowanceEvent.mission_day",
                feature="travel_allowance",
            )
        return event.days
    eligible = min(event.days, max(0, limit.days - day + 1))
    if event.mileage_reimbursement is not None and 0 < eligible < event.days:
        msg = "split actual mileage costs at the continuous mission limit"
        raise InvalidInputError(
            msg,
            field="TravelAllowanceEvent.mileage_reimbursement",
            feature="travel_allowance",
        )
    return eligible


def mission_cutoff(
    event: TravelAllowanceEvent, limit: MissionLimit, days: int, version: str
) -> CalculationDecision:
    """Explain the days left out by the continuous-stay limit.

    Returns:
        The decision with the declared and the payable days.
    """
    return CalculationDecision(
        capability="travel_allowance",
        status=CalculationStatus.FINAL,
        reason_code="continuous_mission_limit",
        rule="work_rules.travel_allowance.mission_expenses.continuous_limit",
        rule_version=version,
        source=limit.provenance.location,
        inputs={
            "limit": str(limit.days),
            "declared_days": str(event.days),
            "paid_days": str(days),
        },
    )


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
