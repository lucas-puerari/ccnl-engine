"""The permits of a person with a serious disability (L. 104/1992 art. 33).

Three days a month for each person assisted (c. 3), taken as whole days or
split into hours; or two hours a day for a child under three (c. 2 and art.
42 c. 1 D.Lgs. 151/2001) or for the disabled worker (c. 6), passed as hours.
Art. 33 c. 4 applies artt. 43 and 44 D.Lgs. 151/2001 to both.  Pass the
event to the run of every month that holds one of its days; each run pays
the days and the hours of its month.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import StrEnum

from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase
from italian_payroll_engine.validators import require_date, require_instance

__all__ = ["FEATURE", "DisabilityPermitEvent", "InsuredPermitKind"]

#: Capability of the permits and of the marriage leave.
FEATURE = "disability_permits"
#: Hours a year of L. 106/2025 art. 2 for each person ill.
_MEDICAL_HOURS = 10
#: First day of the hours of L. 106/2025 art. 2.
_MEDICAL_FROM = date(2026, 1, 1)


class InsuredPermitKind(StrEnum):
    """What the permit is for.

    Attributes:
        DISABILITY: The permits of L. 104/1992 art. 33, paid whole by INPS.
        MEDICAL: The ten hours a year of L. 106/2025 art. 2 for the worker with
            an oncological, disabling or chronic illness, or for a minor child
            with one: one event for each person.
        MARRIAGE: The marriage leave: INPS owes seven days of it to an operaio
            of industry or craft, the employer pays the rest; a public
            administration pays all of it.
    """

    DISABILITY = "disability"
    MEDICAL = "medical"
    MARRIAGE = "marriage"


def _check_order(days: tuple[date, ...], field: str) -> None:
    if list(days) != sorted(set(days)):
        msg = f"{field} must be in order, each day once"
        raise InvalidInputError(msg, field=field, feature=FEATURE)


@dataclass(frozen=True, slots=True)
class DisabilityPermitEvent:
    """Days and hours of permit to assist a person with a serious disability.

    INPS pays them in full and the employer advances the indemnity (art. 43
    D.Lgs. 151/2001, which art. 33 c. 4 L. 104/1992 applies); they are
    covered by figurative contributions (art. 44).  A worker who
    assists more than one person has three days for each.  Hours a month
    are at most the three days as hours: the weekly hours over the working
    days of the week, times three (INPS msg. 16866/2007); the engine pays
    the hours stated and does not check that limit.

    Attributes:
        days: The whole days of permit, in order, each once; ``()`` when
            the permits of the event are all in hours.
        hours: The days of permit taken in hours, in order, each once and
            none of them a whole day of permit.
        kind: What the permit is for, the L. 104/1992 by default.  A medical
            permit is of ten hours at most, one at least on each day, and of
            whole hours where INPS pays them (circ. 152/2025 par. 4);
            a marriage leave in days, all of them, passed to every run it
            touches.
        permit_base_pay: The pay of the month before a medical permit, which
            its indemnity is computed on; ``None`` when not stated, a missing
            fact: the pay of the run stands for it.

    Raises:
        InvalidInputError: When neither ``days`` nor ``hours`` holds a day,
            either is not a tuple, holds a value of the wrong type, or a
            day twice or out of order, or a day is both whole and in hours;
            when a medical permit holds days, less than an hour, more than ten
            hours or a date before 2026, or a marriage leave holds hours.
    """

    days: tuple[date, ...]
    hours: tuple[LeaveHours, ...] = ()
    kind: InsuredPermitKind = InsuredPermitKind.DISABILITY
    permit_base_pay: InpsSicknessBase | None = None

    def __post_init__(self) -> None:  # noqa: D105
        for name in ("days", "hours"):
            if not isinstance(getattr(self, name), tuple):
                msg = f"DisabilityPermitEvent.{name} must be a tuple"
                raise InvalidInputError(
                    msg, field=f"DisabilityPermitEvent.{name}", feature=FEATURE
                )
        if not self.days and not self.hours:
            field = "DisabilityPermitEvent.days"
            msg = f"{field} or DisabilityPermitEvent.hours must hold a day"
            raise InvalidInputError(msg, field=field, feature=FEATURE)
        for day in self.days:
            require_date(day, "DisabilityPermitEvent.days", feature=FEATURE)
        for item in self.hours:
            require_instance(
                item, LeaveHours, "DisabilityPermitEvent.hours", feature=FEATURE
            )
        _check_order(self.days, "DisabilityPermitEvent.days")
        hour_days = tuple(item.day for item in self.hours)
        _check_order(hour_days, "DisabilityPermitEvent.hours")
        if set(self.days).intersection(hour_days):
            msg = "DisabilityPermitEvent.hours must not hold a whole day of permit"
            raise InvalidInputError(
                msg, field="DisabilityPermitEvent.hours", feature=FEATURE
            )
        self._check_kind()

    def _check_kind(self) -> None:
        name = "DisabilityPermitEvent.kind"
        require_instance(self.kind, InsuredPermitKind, name, feature=FEATURE)
        if self.permit_base_pay is not None:
            require_instance(
                self.permit_base_pay,
                InpsSicknessBase,
                "DisabilityPermitEvent.permit_base_pay",
                feature=FEATURE,
            )
        total = sum((item.hours for item in self.hours), Decimal(0))
        if self.kind is InsuredPermitKind.MEDICAL and (
            self.days
            or any(item.hours < 1 for item in self.hours)
            or total > _MEDICAL_HOURS
            or self.event_date < _MEDICAL_FROM
        ):
            msg = (
                f"{name}: a medical permit is ten hours at most, one or more a "
                "day, from 2026"
            )
            raise InvalidInputError(msg, field=name, feature=FEATURE)
        if self.kind is InsuredPermitKind.MARRIAGE and self.hours:
            msg = f"{name}: a marriage leave is taken in days, not in hours"
            raise InvalidInputError(msg, field=name, feature=FEATURE)

    @property
    def event_date(self) -> date:
        """First day of permit, whole or in hours."""
        return min(self._all_days())

    def _all_days(self) -> tuple[date, ...]:
        return self.days + tuple(item.day for item in self.hours)

    def within(self, first: date, last: date) -> tuple[date, date] | None:
        """Return the first and last day of permit within ``first``-``last``.

        Returns:
            The first and last day of permit, whole or in hours, in the
            span; ``None`` when none.
        """
        inside = [day for day in self._all_days() if first <= day <= last]
        return (min(inside), max(inside)) if inside else None

    def days_within(self, first: date, last: date) -> tuple[date, ...]:
        """Return the whole days of permit within ``first``-``last``.

        Returns:
            Those days, in order.
        """
        return tuple(day for day in self.days if first <= day <= last)

    def hours_within(self, first: date, last: date) -> Decimal:
        """Return the hours of permit within ``first``-``last``.

        Returns:
            Their sum, zero when none.
        """
        return sum(
            (item.hours for item in self.hours if first <= item.day <= last),
            Decimal(0),
        )
