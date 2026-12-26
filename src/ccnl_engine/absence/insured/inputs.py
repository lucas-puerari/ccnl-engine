"""Absences an insurer pays: a maternity leave and a work injury.

Pass the same event to every regular run whose month it touches: each run
pays the days of its month within the employment.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Literal, get_args

from ccnl_engine.errors import InvalidInputError
from ccnl_engine.sickness.base.inputs import InpsSicknessBase
from ccnl_engine.validators import (
    require_bool,
    require_date,
    require_decimal,
    require_instance,
    require_int,
)

__all__ = [
    "MaternityLeaveEvent",
    "MaternityVariablePay",
    "PaternityLeaveEvent",
    "WorkInjuryEvent",
]

_MATERNITY = "maternity_leave"
_INJURY = "workplace_injury"
_PATERNITY = "paternity_leave"
_ZERO = Decimal(0)
#: Twenty statutory days of a multiple birth and the days a CCNL adds.
_MAX_PATERNITY_DAYS = 25


def _clip(
    first: date, last: date, period: tuple[date, date]
) -> tuple[date, date] | None:
    """Return the days of ``first``-``last`` within ``period``, if any.

    Returns:
        The first and last day in common, ``None`` when they share none.
    """
    start, end = max(first, period[0]), min(last, period[1])
    return None if end < start else (start, end)


type MaternityVariableKind = Literal[
    "unit_productivity", "individual_or_group_targets", "work_performed"
]
_VARIABLE_KINDS = frozenset(get_args(MaternityVariableKind.__value__))


@dataclass(frozen=True, slots=True)
class MaternityVariablePay:
    """Normally earned monthly variable pay, classified by its source."""

    kind: MaternityVariableKind
    monthly_amount: Decimal

    def __post_init__(self) -> None:  # noqa: D105
        if self.kind not in _VARIABLE_KINDS:
            field = "MaternityVariablePay.kind"
            msg = "unknown maternity variable pay kind"
            raise InvalidInputError(msg, field=field, feature=_MATERNITY)
        require_decimal(
            self.monthly_amount,
            "MaternityVariablePay.monthly_amount",
            feature=_MATERNITY,
            minimum=_ZERO,
        )


@dataclass(frozen=True, slots=True)
class MaternityLeaveEvent:
    """A compulsory maternity leave, or the father's in its place (art. 28).

    Attributes:
        started_on: First day of the leave.
        ended_on: Last day of the leave.
        maternity_base_pay: Pay of the month before the leave, which the INPS
            indemnity is computed on (art. 23 D.Lgs. 151/2001: the pay of
            that month and the daily rateo of the 13th and of the other
            payments, over 30); ``None`` when not stated.
        variable_pay: Normally earned monthly amounts by kind, used only in
            the CCNL integration target, never in the INPS base.
        first_day_of_leave: First day of the leave of the same maternity when
            an earlier event holds it, moved on by the days of any break
            between the two; ``None`` for a leave that starts here.

    Raises:
        InvalidInputError: When a day is not a date, the days are out of order
            or ``maternity_base_pay`` is not an :class:`InpsSicknessBase`.
    """

    started_on: date
    ended_on: date
    maternity_base_pay: InpsSicknessBase | None = None
    variable_pay: tuple[MaternityVariablePay, ...] = ()
    first_day_of_leave: date | None = None

    def __post_init__(self) -> None:  # noqa: D105
        for name in ("started_on", "ended_on"):
            path = f"MaternityLeaveEvent.{name}"
            require_date(getattr(self, name), path, feature=_MATERNITY)
        field = "MaternityLeaveEvent.first_day_of_leave"
        first = self.first_day_of_leave
        require_date(first, field, feature=_MATERNITY, optional=True)
        if first is not None and first > self.started_on:
            msg = f"{field} must not follow started_on"
            raise InvalidInputError(msg, field=field, feature=_MATERNITY)
        require_instance(
            self.maternity_base_pay,
            InpsSicknessBase,
            "MaternityLeaveEvent.maternity_base_pay",
            feature=_MATERNITY,
            optional=True,
        )
        field = "MaternityLeaveEvent.variable_pay"
        if not isinstance(self.variable_pay, tuple) or any(
            not isinstance(item, MaternityVariablePay) for item in self.variable_pay
        ):
            msg = "variable_pay must be a tuple of MaternityVariablePay"
            raise InvalidInputError(msg, field=field, feature=_MATERNITY)
        if len({item.kind for item in self.variable_pay}) != len(self.variable_pay):
            msg = "variable_pay kinds must be unique"
            raise InvalidInputError(msg, field=field, feature=_MATERNITY)
        if self.ended_on < self.started_on:
            field = "MaternityLeaveEvent.ended_on"
            msg = f"{field} must not precede started_on"
            raise InvalidInputError(msg, field=field, feature=_MATERNITY)

    @property
    def event_date(self) -> date:
        """First day of the leave."""
        return self.started_on

    def within(self, first: date, last: date) -> tuple[date, date] | None:
        """Return the days of the leave within ``first``-``last``.

        Returns:
            The first and last day in common, ``None`` when none.
        """
        return _clip(self.started_on, self.ended_on, (first, last))


@dataclass(frozen=True, slots=True)
class PaternityLeaveEvent:
    """A compulsory paternity leave (congedo di paternità obbligatorio).

    Ten working days, twenty for a multiple birth, taken whole and even
    apart, within two months before and five months after the birth (art.
    27-bis D.Lgs. 151/2001); INPS pays them in full on the pay of the month
    before (art. 29).  Pass the event to the run of every month that holds
    one of its days; each run pays the days of its month.

    Attributes:
        days: The working days of leave, in order, each once.
        paternity_base_pay: Pay of the month before the leave, which the
            INPS indemnity is computed on (art. 23, which art. 29 applies);
            ``None`` when not stated.
        multiple_birth: Whether the leave is for a multiple birth: INPS pays
            twenty days, not ten, and the days a CCNL adds follow them.
        days_taken_before: Days of the same leave, for the same birth,
            taken in earlier events: ``days`` follow them in the count of
            the days INPS and the CCNL pay.  One event should hold every day
            of a leave; a leave asked in parts states the days before.

    Raises:
        InvalidInputError: When ``days`` is empty, holds more than 25 days,
            a day that is not a date, a day twice or out of order,
            ``paternity_base_pay`` is not an :class:`InpsSicknessBase`, or
            ``days_taken_before`` is not a count leaving room for ``days``.
    """

    days: tuple[date, ...]
    paternity_base_pay: InpsSicknessBase | None = None
    multiple_birth: bool = False
    days_taken_before: int = 0

    def __post_init__(self) -> None:  # noqa: D105
        field = "PaternityLeaveEvent.days"
        if not isinstance(self.days, tuple) or not 1 <= len(self.days) <= (
            _MAX_PATERNITY_DAYS
        ):
            msg = f"{field} must be a tuple of 1 to {_MAX_PATERNITY_DAYS} days"
            raise InvalidInputError(msg, field=field, feature=_PATERNITY)
        for day in self.days:
            require_date(day, field, feature=_PATERNITY)
        if list(self.days) != sorted(set(self.days)):
            msg = f"{field} must be in order, each day once"
            raise InvalidInputError(msg, field=field, feature=_PATERNITY)
        require_instance(
            self.paternity_base_pay,
            InpsSicknessBase,
            "PaternityLeaveEvent.paternity_base_pay",
            feature=_PATERNITY,
            optional=True,
        )
        path = "PaternityLeaveEvent.multiple_birth"
        require_bool(self.multiple_birth, path, feature=_PATERNITY)
        require_int(
            self.days_taken_before,
            "PaternityLeaveEvent.days_taken_before",
            feature=_PATERNITY,
            minimum=0,
            maximum=_MAX_PATERNITY_DAYS - len(self.days),
        )

    @property
    def event_date(self) -> date:
        """First day of the leave."""
        return self.days[0]

    @property
    def started_on(self) -> date:
        """First day of the leave: the month before it gives the base."""
        return self.days[0]

    def within(self, first: date, last: date) -> tuple[date, date] | None:
        """Return the first and last day of leave within ``first``-``last``.

        Returns:
            The first and last day of leave in the span, ``None`` when none.
        """
        inside = [day for day in self.days if first <= day <= last]
        return (inside[0], inside[-1]) if inside else None

    def days_within(self, first: date, last: date) -> tuple[date, ...]:
        """Return the days of leave within ``first``-``last``.

        Returns:
            Those days, in order.
        """
        return tuple(day for day in self.days if first <= day <= last)


@dataclass(frozen=True, slots=True)
class WorkInjuryEvent:
    """A temporary absolute inability after a work injury.

    Attributes:
        injury_on: Day of the injury, paid in full by the employer.
        ended_on: Last day of the inability.
        inail_extra_months_pay: Daily pay of the 13th and the further extra
            months in the INAIL base; ``None`` for a twelfth of it each.
        inail_ferie_pay: Daily pay of the ferie in it (a notice if withheld).
        unjustified_absence_hours_before: Hours of unjustified absence in the
            calendar month before, for a CCNL that cuts its pay for them.
        disease_days_before: For an occupational disease (its first
            day is ``injury_on``), the days of the earlier ones in the same
            twelve months, 0 for none; ``None`` for an injury.

    Raises:
        InvalidInputError: When a field is not of its type or the inability
            ends before the injury.
    """

    injury_on: date
    ended_on: date
    inail_extra_months_pay: Decimal | None = None
    inail_ferie_pay: Decimal | None = None
    unjustified_absence_hours_before: Decimal | None = None
    disease_days_before: int | None = None

    def __post_init__(self) -> None:  # noqa: D105
        for name in (
            "inail_extra_months_pay",
            "inail_ferie_pay",
            "unjustified_absence_hours_before",
        ):
            path, value = f"WorkInjuryEvent.{name}", getattr(self, name)
            require_decimal(value, path, feature=_INJURY, minimum=_ZERO, optional=True)
        path, value = "WorkInjuryEvent.disease_days_before", self.disease_days_before
        require_int(value, path, feature=_INJURY, minimum=0, optional=True)
        for name in ("injury_on", "ended_on"):
            path = f"WorkInjuryEvent.{name}"
            require_date(getattr(self, name), path, feature=_INJURY)
        if self.ended_on < self.injury_on:
            field = "WorkInjuryEvent.ended_on"
            msg = f"{field} must not precede injury_on"
            raise InvalidInputError(msg, field=field, feature=_INJURY)

    @property
    def event_date(self) -> date:
        """Day of the injury."""
        return self.injury_on

    def within(self, first: date, last: date) -> tuple[date, date] | None:
        """Return the days of the inability within ``first``-``last``.

        Returns:
            The first and last day in common, the injury day included,
            ``None`` when none.
        """
        return _clip(self.injury_on, self.ended_on, (first, last))
