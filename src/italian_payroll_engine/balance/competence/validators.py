"""Validation of the items the competence state holds."""

from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING

from italian_payroll_engine.collection.validators import items_of_type, tuple_of
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.validators import reject

if TYPE_CHECKING:
    from italian_payroll_engine.balance.competence.models import EmploymentAccrualState

__all__ = ["Span", "checked_episodes", "checked_spans", "items"]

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


def items[T](value: object, path: str, cls: type[T]) -> tuple[T, ...]:
    """Return ``value`` as a tuple of ``cls``, rejected with ``path`` otherwise.

    Returns:
        The items as a tuple.
    """
    return tuple_of(value, path, items_of_type(cls, feature=_FEATURE), feature=_FEATURE)


def checked_episodes(
    state: EmploymentAccrualState, path: str
) -> tuple[SicknessEpisode, ...]:
    """Return the validated sickness episodes of ``state``.

    Returns:
        The episodes as a tuple.

    Raises:
        InvalidInputError: When an item is not a sickness episode, two share
            an id or they are out of start order.
    """
    episodes = tuple_of(
        state.sickness_episodes,
        path,
        items_of_type(SicknessEpisode, feature=_FEATURE),
        feature=_FEATURE,
    )
    ids = [e.episode_id for e in episodes]
    starts = [e.started_on for e in episodes]
    if len(set(ids)) != len(ids) or starts != sorted(starts):
        msg = f"sickness episodes must have distinct ids, in start order; got {ids}"
        raise InvalidInputError(msg, field=path, feature=_FEATURE)
    return episodes
