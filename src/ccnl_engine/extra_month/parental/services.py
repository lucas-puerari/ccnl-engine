"""The parental-leave days an extra month does not accrue, by extra month."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.event.facade import ParentalLeaveEvent
from ccnl_engine.extra_month.days import absence_days

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from datetime import date

    from ccnl_engine.event.facade import WorkEvent
    from ccnl_engine.extra_month.parental.models import ParentalLeaveAccrual
    from ccnl_engine.extra_month.schedule.models import ExtraMonthKind

__all__ = ["KindDays", "kind_non_accruing"]

#: Days that accrue no rateo of one extra month only, by extra month.
type KindDays = Mapping[ExtraMonthKind, frozenset[date]]


def kind_non_accruing(
    clause: ParentalLeaveAccrual | None, events: Iterable[WorkEvent]
) -> KindDays:
    """Return the parental-leave days each extra month of ``clause`` loses.

    A day of a :class:`ParentalLeaveEvent` before ``clause.accrues_from``
    accrues no rateo of the extra months of ``clause.kinds``.  An hourly
    parental leave is not one: the day it falls on is a day worked.

    Returns:
        The days by extra month; empty without the clause or such a day.
    """
    if clause is None:
        return {}
    days = frozenset(
        day
        for event in events
        if isinstance(event, ParentalLeaveEvent)
        for day in absence_days(event.started_on, event.ended_on)
        if day < clause.accrues_from
    )
    if not days:
        return {}
    return dict.fromkeys(clause.kinds, days)
