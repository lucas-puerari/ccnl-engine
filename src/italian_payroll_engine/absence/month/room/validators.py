"""The days of a month no two absences may both hold."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.month.room.rules import (
    PAID_SUSPENSIONS,
    UNPAID_LEAVES,
    suspended_days,
    whole_days,
)
from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from datetime import date

__all__ = ["check_days_held_once"]


def check_days_held_once(
    events: tuple[object, ...], employed: tuple[date, date] | None
) -> None:
    """Reject a day of a leave without employer pay another absence holds.

    The absences of a month deduct its pay together, so a day stated twice
    would no longer exceed it: INPS would pay it twice, or the second absence
    deduct nothing.  Two unpaid absences alone keep the check on the pay, and
    a suspension by the hour leaves the rest of its day.

    Args:
        events: The events of the run.
        employed: First and last employed day of the month of the run.

    Raises:
        InvalidInputError: When a parental or extraordinary leave, or an
            unpaid absence of whole days, shares a day with another
            suspension or, beside one, with another absence.
    """
    if employed is None or not any(isinstance(e, PAID_SUSPENSIONS) for e in events):
        return
    seen: dict[date, object] = {}
    for event in events:
        unpaid = isinstance(event, (AbsenceEvent, *UNPAID_LEAVES))
        days = (
            whole_days(event)
            if isinstance(event, AbsenceEvent)
            else suspended_days(event, employed)
        )
        for day in sorted(days):
            other = seen.setdefault(day, event)
            if other is event:
                continue
            if unpaid or isinstance(other, (AbsenceEvent, *UNPAID_LEAVES)):
                names = f"{type(other).__name__} and {type(event).__name__}"
                msg = (
                    f"{names} both hold {day}: a day of the month is deducted "
                    "and paid by one absence"
                )
                raise InvalidInputError(
                    msg, field=type(event).__name__, feature="absence"
                )
