"""Hours of a payroll period, with their services and their other levels."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import cast

from italian_payroll_engine.collection.validators import items_of_type, tuple_of
from italian_payroll_engine.employment.fact.inputs import FEATURE
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import require_decimal, require_str

__all__ = ["ContributableHours", "LevelHours"]

_ZERO = Decimal(0)


@dataclass(frozen=True, slots=True)
class LevelHours:
    """Ordinary hours of a month worked on the duties of a higher level.

    Attributes:
        level_code: Code of the level of the duties.
        hours: Hours worked on them, above zero.

    Raises:
        InvalidInputError: When the code is not a string or the hours are not a
            positive finite ``Decimal``.
    """

    level_code: str
    hours: Decimal

    def __post_init__(self) -> None:  # noqa: D105
        require_str(self.level_code, "LevelHours.level_code", feature=FEATURE)
        require_decimal(self.hours, "LevelHours.hours", feature=FEATURE, positive=True)


@dataclass(frozen=True, slots=True)
class ContributableHours:
    """Hours worked and paid in a period that are subject to INPS contributions.

    Zero is valid (a period with no paid hours).

    Attributes:
        value: Finite :class:`~decimal.Decimal` number of hours, ``>= 0``.
        services: Hours of each separate service of the month, summing to
            ``value``, for a worker a CCNL pays a minimum per service (the
            extra of Turismo art. 155 c. 3); empty when not stated.
        at_levels: Hours of ``value`` worked on the duties of a higher level,
            one entry per level, for a worker a CCNL pays by the hour
            (Edilizia ANCE Art. 3: "la retribuzione propria delle nuove
            mansioni durante il periodo per il quale vi resta adibito"), or
            hours earning an exceptional duty premium on top of monthly pay.
            Empty states none. Read only in ``PeriodFacts.ordinary_hours_worked``.

    Raises:
        InvalidInputError: When ``value`` is not a finite Decimal or is
            negative, a service is not positive or the services do not sum
            to ``value``, or the hours at other levels repeat a level or
            exceed ``value``.
    """

    value: Decimal
    services: tuple[Decimal, ...] = ()
    at_levels: tuple[LevelHours, ...] = ()

    def __post_init__(self) -> None:  # noqa: D105
        require_decimal(
            self.value, "ContributableHours.value", feature=FEATURE, minimum=_ZERO
        )
        path = "ContributableHours.services"
        services = tuple_of(self.services, path, _service, feature=FEATURE)
        if services and sum(services, _ZERO) != self.value:
            msg = f"{path} must sum to value {self.value}, got {sum(services)}"
            raise InvalidInputError(msg, field=path, feature=FEATURE)
        path = "ContributableHours.at_levels"
        item = items_of_type(LevelHours, feature=FEATURE)
        levels = tuple_of(self.at_levels, path, item, feature=FEATURE)
        object.__setattr__(self, "services", services)
        object.__setattr__(self, "at_levels", levels)
        if len({x.level_code for x in levels}) < len(levels):
            msg = f"{path} must hold each level once"
            raise InvalidInputError(msg, field=path, feature=FEATURE)
        if self.own < _ZERO:
            msg = f"{path} must not exceed value {self.value}"
            raise InvalidInputError(msg, field=path, feature=FEATURE)

    @property
    def own(self) -> Decimal:
        """Hours worked at the level of the employment."""
        return self.value - sum((x.hours for x in self.at_levels), _ZERO)


def _service(value: object, path: str) -> Decimal:
    require_decimal(value, path, feature=FEATURE, positive=True)
    return cast("Decimal", value)
