"""Validation of the absence spans the competence state keeps for the notice."""

from __future__ import annotations

from datetime import date, datetime

from ccnl_engine.collection.validators import tuple_of
from ccnl_engine.validators import reject

__all__ = ["Span", "checked_spans"]

#: First and last day of an absence.
type Span = tuple[date, date]

_FEATURE = "accrual_state"
_SPAN = "a (first day, last day) pair, the first not after the last"


def _day(value: object) -> bool:
    return isinstance(value, date) and not isinstance(value, datetime)


def _span(value: object, path: str) -> Span:
    """Return ``value`` as the first and last day of an absence.

    Returns:
        The ``(first, last)`` pair.
    """
    if not (
        isinstance(value, tuple | list)
        and len(value) == 2
        and _day(value[0])
        and _day(value[1])
        and value[0] <= value[1]
    ):
        reject(path, _SPAN, value, feature=_FEATURE)
    return value[0], value[1]


def checked_spans(value: object, path: str) -> tuple[Span, ...]:
    """Return ``value`` validated as distinct absence spans in day order.

    Returns:
        The spans as a tuple.
    """
    spans = tuple_of(value, path, _span, feature=_FEATURE)
    if list(spans) != sorted(set(spans)):
        reject(path, "distinct spans, in day order", value, feature=_FEATURE)
    return spans
