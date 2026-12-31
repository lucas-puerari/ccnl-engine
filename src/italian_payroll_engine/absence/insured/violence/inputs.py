"""The leave of a worker in a certified protection path from gender violence.

Art. 24 D.Lgs. 80/2015: up to three months, 90 working days (INPS circ.
65/2016 par. 1), within three years from the start of the certified path,
taken by the day or by the hour.  An hourly day is "pari alla metà
dell'orario medio giornaliero" of the pay period before the one the leave
starts in (c. 5), and INPS pays it half the daily indemnity (circ. 65/2016
par. 1).  The leave is not open to domestic workers (circ. 65/2016 par. 6)
nor after the employment ends.  Pass the event to the run of every month
that holds one of its days; each run pays the days of its month. The caller
certifies the work schedule and the three-year window from the start of the
protection path, including any extension counted in working days.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.validators import (
    require_date,
    require_decimal,
    require_instance,
)

__all__ = ["FEATURE", "GenderViolenceLeaveEvent"]

#: Capability of the leave.
FEATURE = "gender_violence_leave"
#: Most days an event may hold: a year of leave, the longest a CCNL grants.
_MAX_ENTRIES = 366
_OWNER = "GenderViolenceLeaveEvent"


@dataclass(frozen=True, slots=True)
class GenderViolenceLeaveEvent:
    """A leave of art. 24 D.Lgs. 80/2015, by the day, by the hour or both.

    Attributes:
        days: The working days of leave taken whole, in order, each once.
        hours: The days of leave taken by the hour, in order, each once and
            none among ``days``; each holds the hours of that day, half the
            average daily hours of the pay period before the leave, and
            counts as half a day of leave.
        violence_base_pay: Pay of the month before the leave, its fixed and
            continuous items only, which the INPS indemnity is computed on
            (art. 24 c. 4; art. 23 D.Lgs. 151/2001 by circ. 65/2016 par. 1);
            ``None`` when not stated.  Leave out a diaria fissa stated in
            ``PeriodFacts.agreed_diaria_average``, whose pay share the
            employer pays: it would be paid twice.
        days_taken_before: Days of the same leave taken in earlier events
            within the three years, in halves (an hourly day is half a day):
            ``days`` and ``hours`` follow them in the count of the days INPS
            and the CCNL pay.

    Raises:
        InvalidInputError: When the event holds no day, a day that is not a
            date, a day twice or out of order, an hourly day among ``days``,
            ``violence_base_pay`` is not an :class:`InpsSicknessBase`, or
            ``days_taken_before`` is not a non-negative count of halves.
    """

    days: tuple[date, ...] = ()
    hours: tuple[LeaveHours, ...] = ()
    violence_base_pay: InpsSicknessBase | None = None
    days_taken_before: Decimal = Decimal(0)

    def __post_init__(self) -> None:  # noqa: D105
        self._check_days()
        require_instance(
            self.violence_base_pay,
            InpsSicknessBase,
            f"{_OWNER}.violence_base_pay",
            feature=FEATURE,
            optional=True,
        )
        field = f"{_OWNER}.days_taken_before"
        require_decimal(
            self.days_taken_before, field, feature=FEATURE, minimum=Decimal(0)
        )
        if (self.days_taken_before * 2) % 1:
            msg = f"{field} must count whole or half days"
            raise InvalidInputError(msg, field=field, feature=FEATURE)

    def _check_days(self) -> None:
        for name, values in (("days", self.days), ("hours", self.hours)):
            if not isinstance(values, tuple) or len(values) > _MAX_ENTRIES:
                msg = f"{_OWNER}.{name} must be a tuple of at most {_MAX_ENTRIES}"
                raise InvalidInputError(msg, field=f"{_OWNER}.{name}", feature=FEATURE)
        for day in self.days:
            require_date(day, f"{_OWNER}.days", feature=FEATURE)
        for item in self.hours:
            require_instance(item, LeaveHours, f"{_OWNER}.hours", feature=FEATURE)
        hourly = [item.day for item in self.hours]
        for name, dates in (("days", list(self.days)), ("hours", hourly)):
            if dates != sorted(set(dates)):
                msg = f"{_OWNER}.{name} must be in order, each day once"
                raise InvalidInputError(msg, field=f"{_OWNER}.{name}", feature=FEATURE)
        if not self.days and not self.hours:
            msg = f"{_OWNER} holds no day of leave"
            raise InvalidInputError(msg, field=f"{_OWNER}.days", feature=FEATURE)
        if set(self.days) & set(hourly):
            msg = f"{_OWNER}: a day is both whole and by the hour"
            raise InvalidInputError(msg, field=f"{_OWNER}.hours", feature=FEATURE)

    @property
    def all_days(self) -> tuple[date, ...]:
        """Every day of leave, whole or by the hour, in order."""
        return tuple(sorted((*self.days, *(item.day for item in self.hours))))

    @property
    def event_date(self) -> date:
        """First day of the leave."""
        return self.all_days[0]

    @property
    def started_on(self) -> date:
        """First day of the leave: the month before it gives the base."""
        return self.all_days[0]

    @property
    def ended_on(self) -> date:
        """Last day of the leave."""
        return self.all_days[-1]

    def within(self, first: date, last: date) -> tuple[date, date] | None:
        """Return the first and last day of leave within ``first``-``last``.

        Returns:
            The first and last day of leave in the span, ``None`` when none.
        """
        inside = [day for day in self.all_days if first <= day <= last]
        return (inside[0], inside[-1]) if inside else None
