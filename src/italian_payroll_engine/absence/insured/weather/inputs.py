"""The hours the weather stopped the work, on a building site or on a farm.

The wage guarantee of INPS (cassa integrazione ordinaria, D.Lgs. 148/2015)
pays the hours not worked.  The employer advances it with the pay of the month
and, for the hours the worker was kept on the site, may owe the rest of his
pay (Edilizia ANCE Artt. 8-9).  Pass the event to the run that posts the pay
of its month, and leave its hours out of the ordinary hours worked.  On a farm
the wage guarantee is the CISOA (L. 457/1972), due by the day.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from italian_payroll_engine.collection.validators import items_of_type, tuple_of
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import (
    require_bool,
    require_date,
    require_decimal,
    require_int,
)

__all__ = ["FEATURE", "WeatherStopDay", "WeatherStopEvent"]

#: Capability of the event.
FEATURE = "weather_stop"
_ZERO = Decimal(0)
_DAY_HOURS = Decimal(24)
_DAYS = "WeatherStopEvent.days"


@dataclass(frozen=True, slots=True)
class WeatherStopDay:
    """The hours of one day the weather stopped the work.

    Attributes:
        day: The day.
        hours: Hours of integration of the day: those the worker would have
            worked, all the stops of the day together.
        on_site: Those of ``hours`` the employer kept the worker on the site,
            zero when it sent him home; ``None`` when not stated.

    Raises:
        InvalidInputError: When ``day`` is not a date, ``hours`` is not above
            0 and at most 24, or ``on_site`` is negative or above ``hours``.
    """

    day: date
    hours: Decimal
    on_site: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        require_date(self.day, "WeatherStopDay.day", feature=FEATURE)
        require_decimal(
            self.hours,
            "WeatherStopDay.hours",
            feature=FEATURE,
            positive=True,
            maximum=_DAY_HOURS,
        )
        if self.on_site is not None:
            require_decimal(
                self.on_site,
                "WeatherStopDay.on_site",
                feature=FEATURE,
                minimum=_ZERO,
                maximum=self.hours,
            )


@dataclass(frozen=True, slots=True)
class WeatherStopEvent:
    """The stops of a month because of the weather.

    Attributes:
        days: The days with a stop, in order, each once, of one month.
        pending_hours: Hours of integration of earlier months the employer
            advanced and INPS has not authorised yet: they use up the hours
            the CCNL makes it advance (Edilizia ANCE Art. 9: 150).  Of a
            building site alone, as the three below are of a farm.
        days_in_year: Days of CISOA the worker had in the year before these;
            ``None`` when not stated.  Those INPS paid from July 2026 do not
            count.
        daily_pay_before: Average daily pay of the month before the stop, without
            the twelfths of the extra months, which INPS measures the CISOA of a
            farm on; ``None`` takes the pay of the month of the run.
        other_cause: The days are of a cause of the CISOA other than the weather
            (L. 457/1972 art. 8: neither the employer's nor the worker's fault).

    Raises:
        InvalidInputError: When there is no day, the days are out of order,
            repeated or of more than one month, ``pending_hours`` is negative,
            ``days_in_year`` is not a whole number from 0, ``other_cause`` is
            not a bool or ``daily_pay_before`` is not above 0.
    """

    days: tuple[WeatherStopDay, ...]
    pending_hours: Decimal = _ZERO
    days_in_year: int | None = None
    other_cause: bool = False
    daily_pay_before: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        item = items_of_type(WeatherStopDay, feature=FEATURE)
        days = tuple_of(self.days, _DAYS, item, feature=FEATURE)
        object.__setattr__(self, "days", days)
        dates = [x.day for x in days]
        if not dates or dates != sorted(set(dates)):
            msg = f"{_DAYS} must hold at least a day, in order, each once"
            raise InvalidInputError(msg, field=_DAYS, feature=FEATURE)
        if len({(x.year, x.month) for x in dates}) > 1:
            msg = f"{_DAYS} must be of one month: pass an event to each run"
            raise InvalidInputError(msg, field=_DAYS, feature=FEATURE)
        require_decimal(
            self.pending_hours,
            "WeatherStopEvent.pending_hours",
            feature=FEATURE,
            minimum=_ZERO,
        )
        name = "WeatherStopEvent.days_in_year"
        require_int(self.days_in_year, name, feature=FEATURE, minimum=0, optional=True)
        require_bool(self.other_cause, "WeatherStopEvent.other_cause", feature=FEATURE)
        require_decimal(
            self.daily_pay_before,
            "WeatherStopEvent.daily_pay_before",
            feature=FEATURE,
            positive=True,
            optional=True,
        )

    @property
    def event_date(self) -> date:
        """First day with a stop."""
        return self.days[0].day

    @property
    def hours(self) -> Decimal:
        """Hours of integration of the month."""
        return sum((x.hours for x in self.days), _ZERO)

    def within(self, first: date, last: date) -> tuple[date, date] | None:
        """Return the first and last day when all are within ``first``-``last``.

        Returns:
            The first and last day with a stop; ``None`` when one of them is
            out of the span.
        """
        start, end = self.days[0].day, self.days[-1].day
        return (start, end) if first <= start and end <= last else None
