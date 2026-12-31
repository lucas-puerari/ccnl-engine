"""Caller-certified monthly hours eligible for ordinary fund support."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.validators import require_date, require_decimal

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

FEATURE = "wage_support"


@dataclass(frozen=True, slots=True)
class WageSupportEvent:
    """One authorised ordinary wage-support claim for the competence month.

    Submission certifies eligibility, including no disqualifying outside work,
    and that the employer advances the amount. Aggregate all eligible hours
    in one event. Use an employed date in the month as ``event_date``.

    ``hours`` are the unworked covered hours; ``scheduled_hours`` is the
    monthly denominator for the caps. Supply the reference gross monthly pay
    and its contractual hourly equivalent from the last payslip. ``deduction``
    is actual ordinary pay withheld this run for the hours, zero if already
    left out of the paid hours. Do not separately post that deduction.
    """

    event_date: date
    hours: Decimal
    scheduled_hours: Decimal
    reference_monthly_pay: Decimal
    reference_hourly_pay: Decimal
    deduction: Decimal

    def __post_init__(self) -> None:
        """Validate the dates and monetary and time facts of the claim."""
        require_date(self.event_date, "WageSupportEvent.event_date", feature=FEATURE)
        for name in (
            "scheduled_hours",
            "reference_monthly_pay",
            "reference_hourly_pay",
        ):
            require_decimal(
                getattr(self, name),
                f"WageSupportEvent.{name}",
                feature=FEATURE,
                positive=True,
            )
        require_decimal(
            self.hours,
            "WageSupportEvent.hours",
            feature=FEATURE,
            positive=True,
            maximum=self.scheduled_hours,
        )
        require_decimal(
            self.deduction,
            "WageSupportEvent.deduction",
            feature=FEATURE,
            minimum=Decimal(0),
        )


def wage_support_errors(events: Iterable[object]) -> tuple[str, ...]:
    """Prevent a monthly ceiling from being applied more than once.

    Returns:
        A validation message for multiple claims, otherwise no errors.
    """
    if sum(isinstance(event, WageSupportEvent) for event in events) > 1:
        return ("aggregate WageSupportEvent hours in one monthly claim",)
    return ()
