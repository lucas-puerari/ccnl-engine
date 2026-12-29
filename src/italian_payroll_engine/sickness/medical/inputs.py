"""One paid medical visit, by the hour or for the whole scheduled day."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import require_date, require_decimal


@dataclass(frozen=True)
class MedicalVisitEvent:
    """One visit on ``event_date``; ``hours=None`` selects whole-day leave.

    ``used_hours`` is the hours already taken in the applicable leave year,
    supplied by the employer. ``daily_hours`` is required to count a whole
    day against the cap. A missing fact leaves the certain pay in place and
    raises a notice. A visit causing illness is a SicknessEpisode instead.
    """

    event_date: date
    hours: Decimal | None = None
    used_hours: Decimal | None = None
    daily_hours: Decimal | None = None

    def __post_init__(self) -> None:
        """Validate measures of this single-day visit.

        Raises:
            InvalidInputError: If the date or measures are invalid.
        """
        require_date(
            self.event_date, "MedicalVisitEvent.event_date", feature="sickness"
        )
        for name, value in (
            ("hours", self.hours),
            ("used_hours", self.used_hours),
            ("daily_hours", self.daily_hours),
        ):
            require_decimal(
                value,
                f"MedicalVisitEvent.{name}",
                feature="sickness",
                minimum=Decimal(0),
                optional=True,
            )
        if self.hours is not None and self.hours <= 0:
            msg = "MedicalVisitEvent.hours must be positive for hourly leave"
            raise InvalidInputError(
                msg, field="MedicalVisitEvent.hours", feature="sickness"
            )
        if self.hours is None and self.daily_hours == 0:
            msg = "MedicalVisitEvent.daily_hours must be positive for a full day"
            raise InvalidInputError(
                msg, field="MedicalVisitEvent.daily_hours", feature="sickness"
            )
        if self.hours is not None and self.daily_hours is not None:
            msg = "MedicalVisitEvent.daily_hours is only for whole-day leave"
            raise InvalidInputError(
                msg, field="MedicalVisitEvent.daily_hours", feature="sickness"
            )
