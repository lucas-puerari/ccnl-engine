"""Duties of a higher level done for a time, the level of the contract unchanged."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from itertools import pairwise

from italian_payroll_engine.collection.validators import items_of_type, tuple_of
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import (
    require_date,
    require_instance,
    require_str,
)

__all__ = ["FEATURE", "HigherDuties", "check_higher_duties"]

#: Feature the higher duties are validated and paid under.
FEATURE = "base_salary"
_OWNER = "HigherDuties"
_PATH = "Employment.higher_duties"


@dataclass(frozen=True, slots=True)
class HigherDuties:
    """A period on the duties of a higher level, without a new level.

    The CCNL says what is owed (Unimatica art. 37: "un compenso di importo
    pari alla differenza fra la retribuzione di fatto percepita e quella
    minima del predetto livello superiore").  A promotion, or the higher
    level acquired by the time spent on its duties, is an
    :class:`~italian_payroll_engine.employment.change.inputs.EmploymentChange` instead.

    Attributes:
        level_code: Level of the duties, above that of the contract.
        started_on: First day of the duties.
        ended_on: Last day of the duties, ``None`` while they go on.
        replaces_absent: Whether the worker stands in for one absent with the
            right to keep the job, a case in which the time spent gives no
            right to the level; ``None`` when not stated.

    Raises:
        InvalidInputError: When a field is not of its type, the code is
            blank or the last day is before the first.
    """

    level_code: str
    started_on: date
    ended_on: date | None = None
    replaces_absent: bool | None = None

    def __post_init__(self) -> None:  # noqa: D105
        require_str(
            self.level_code, f"{_OWNER}.level_code", feature=FEATURE, non_blank=True
        )
        require_date(self.started_on, f"{_OWNER}.started_on", feature=FEATURE)
        if self.ended_on is not None:
            require_date(self.ended_on, f"{_OWNER}.ended_on", feature=FEATURE)
            if self.ended_on < self.started_on:
                msg = f"{_OWNER}.ended_on must not be before started_on"
                raise InvalidInputError(
                    msg, field=f"{_OWNER}.ended_on", feature=FEATURE
                )
        require_instance(
            self.replaces_absent,
            bool,
            f"{_OWNER}.replaces_absent",
            feature=FEATURE,
            optional=True,
        )

    def covers(self, day: date) -> bool:
        """Return whether the worker is on the duties on ``day``.

        Returns:
            Whether ``day`` is not before the first day nor after the last.
        """
        return self.started_on <= day and (
            self.ended_on is None or day <= self.ended_on
        )


def check_higher_duties(value: object) -> tuple[HigherDuties, ...]:
    """Return the periods of an employment, checked.

    Returns:
        The periods as a tuple.

    Raises:
        InvalidInputError: When an item is not a :class:`HigherDuties`, or a
            period starts before the end of the one before it.
    """
    periods = tuple_of(
        value, _PATH, items_of_type(HigherDuties, feature=FEATURE), feature=FEATURE
    )
    for before, after in pairwise(periods):
        if before.ended_on is None or after.started_on <= before.ended_on:
            msg = f"{_PATH} must be in date order, each after the end of the last"
            raise InvalidInputError(msg, field=_PATH, feature=FEATURE)
    return periods
