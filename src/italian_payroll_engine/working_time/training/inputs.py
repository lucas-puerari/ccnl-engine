"""Hours of training outside the working time, as the caller states them."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.validators import require_date, require_decimal

if TYPE_CHECKING:
    from datetime import date

__all__ = ["TrainingHoursEvent"]

_FEATURE = "paid_training"
_NAME = "TrainingHoursEvent"
#: Hours of a month of 31 days: no event of a month can exceed them.
_HOURS_IN_A_MONTH = Decimal(31 * 24)


@dataclass(frozen=True)
class TrainingHoursEvent:
    """Hours of training held outside the worker's shift.

    The CCNL pays them and keeps them out of the working time (Turismo,
    apprendistato 17 aprile 2012 art. 6 c. 3: "le ore di formazione saranno
    retribuite, fermo restando che le stesse non rientrano nel computo
    dell'orario di lavoro"): paid at the worker's hourly base, they count
    toward no overtime, limit or rest.

    Attributes:
        event_date: A day of the month the training was held in.
        hours: Hours of training outside the shift, above 0 and at most 744
            (a month of 31 days).

    Raises:
        InvalidInputError: When a field is not of its type or out of range.
    """

    event_date: date
    hours: Decimal

    def __post_init__(self) -> None:  # noqa: D105
        require_date(self.event_date, f"{_NAME}.event_date", feature=_FEATURE)
        require_decimal(
            self.hours,
            f"{_NAME}.hours",
            feature=_FEATURE,
            positive=True,
            maximum=_HOURS_IN_A_MONTH,
        )
