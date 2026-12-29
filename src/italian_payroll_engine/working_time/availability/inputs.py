"""The availability event of an intermittent worker."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.validators import require_date, require_decimal

if TYPE_CHECKING:
    from datetime import date

__all__ = ["IntermittentAvailabilityEvent"]


@dataclass(frozen=True)
class IntermittentAvailabilityEvent:
    """Availability of an intermittent worker who binds to answer a call.

    D.Lgs. 81/2015 art. 16: the allowance is monthly and divisible; it is
    not due for the time worked, nor while illness or another cause keeps
    the worker from answering.

    Attributes:
        event_date: Date the availability is attributed to: the rule and
            the pay in force on it apply.
        month_share: Share of the month the worker was available and not
            working, above 0 and at most 1.
    """

    event_date: date
    month_share: Decimal

    def __post_init__(self) -> None:  # noqa: D105
        feature = "standby"
        name = "IntermittentAvailabilityEvent"
        require_date(self.event_date, f"{name}.event_date", feature=feature)
        require_decimal(
            self.month_share,
            f"{name}.month_share",
            feature=feature,
            positive=True,
            maximum=Decimal(1),
        )
