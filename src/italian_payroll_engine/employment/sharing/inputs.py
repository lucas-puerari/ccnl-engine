"""The weekly hours of a worker who shares one job with another."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from italian_payroll_engine.employment.fact.inputs import FEATURE, WeeklyHours
from italian_payroll_engine.errors import InvalidInputError

__all__ = ["SharedWeeklyHours"]


@dataclass(frozen=True, slots=True)
class SharedWeeklyHours(WeeklyHours):
    """The hours of one of the two workers of a job (lavoro ripartito).

    Two workers take on one obligation together, and each is paid "in ragione
    della prestazione lavorativa effettivamente eseguita" (CCNL lavoro
    domestico art. 8 c. 4).  A CCNL that pays its minimum by the month (art. 14
    c. 1 a and c. 2) needs the hours of the job to share it; one that pays by
    the hour already pays the worker by :attr:`value`.

    Attributes:
        value: The weekly hours of this worker.
        job_hours: The weekly hours of the job the two workers share.

    Raises:
        InvalidInputError: When the hours are not valid weekly hours, or the
            worker's are not fewer than those of the job.
    """

    job_hours: Decimal

    def __post_init__(self) -> None:  # noqa: D105
        WeeklyHours.__post_init__(self)
        WeeklyHours(self.job_hours)
        if self.value >= self.job_hours:
            msg = (
                "SharedWeeklyHours.value must be below job_hours, the hours of "
                f"both workers; got {self.value} of {self.job_hours}"
            )
            raise InvalidInputError(
                msg, field="SharedWeeklyHours.job_hours", feature=FEATURE
            )
