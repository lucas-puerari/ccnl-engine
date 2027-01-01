"""Validation of the entry absence hours of the competence state."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

from italian_payroll_engine.collection.validators import tuple_of
from italian_payroll_engine.validators import reject

__all__ = ["checked_hours"]

_FEATURE = "accrual_state"
_ZERO = Decimal(0)
_PAIR = "a (day, positive hours) pair"


def _pair(value: object, path: str) -> tuple[date, Decimal]:
    """Return ``value`` as a day with its positive hours.

    A value that is not such a pair is rejected with its path.

    Returns:
        The ``(day, hours)`` pair.
    """
    if not (
        isinstance(value, tuple | list)
        and len(value) == 2
        and isinstance(value[0], date)
        and not isinstance(value[0], datetime)
        and isinstance(value[1], Decimal)
        and value[1].is_finite()
        and value[1] > _ZERO
    ):
        reject(path, _PAIR, value, feature=_FEATURE)
    return value[0], value[1]


def checked_hours(value: object, path: str) -> tuple[tuple[date, Decimal], ...]:
    """Return ``value`` validated as entry absence hours.

    Pairs that are not distinct days in day order are rejected with
    ``path``.

    Returns:
        The pairs as a tuple.
    """
    pairs = tuple_of(value, path, _pair, feature=_FEATURE)
    days = [day for day, _ in pairs]
    if days != sorted(set(days)):
        reject(path, "pairs of distinct days, in day order", value, feature=_FEATURE)
    return pairs
