"""The share of the working days of a month absent without pay.

Terme Federterme art. 18 4) III: "I riposi di cui sopra non matureranno per i
periodi di assenza della lavoratrice o del lavoratore senza diritto a
retribuzione fatta eccezione per i periodi di congedo per maternità, per
paternità e di congedo parentale."  The clause takes off the period of the
absence, not the month it falls in.

The working days run from Monday to the last day of the full-time week, the
national holidays left out: a worker absent on each of them accrues nothing,
whether or not the absence is stated for the holidays too.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ccnl_engine.absence.inputs import AbsenceEvent

__all__ = ["MonthAbsences", "unpaid_absences", "working_days"]

_ZERO, _ONE = Decimal(0), Decimal(1)


@dataclass(frozen=True)
class MonthAbsences:
    """The absences without pay of a month.

    Attributes:
        share: Share of the working days of the month they take.
        whole: Working days absent from first to last hour.
    """

    share: Decimal
    whole: frozenset[date]


def working_days(
    month: date, week_days: int, holidays: frozenset[date]
) -> tuple[date, ...]:
    """Return the working days of the month of ``month``.

    Returns:
        The first ``week_days`` days of each week, without the ``holidays``.
    """
    first = month.replace(day=1)
    days = (first + timedelta(days=n) for n in range(31))
    return tuple(
        day
        for day in days
        if day.month == month.month
        and day.weekday() < week_days
        and day not in holidays
    )


def _taken(event: AbsenceEvent, day_hours: Decimal, held: int) -> Decimal:
    """Return the part of each of the ``held`` working days ``event`` takes.

    Returns:
        One when no pay is due for its days, else its working days or hours
        over ``held``.
    """
    if event.no_pay_due:
        return _ONE
    if event.working_days is not None:
        return Decimal(event.working_days) / held
    return event.hours / (day_hours * held)


def unpaid_absences(
    days: tuple[date, ...],
    absences: Iterable[AbsenceEvent],
    suspended: frozenset[date],
    day_hours: Decimal,
) -> MonthAbsences:
    """Return the absences without pay among the working ``days`` of a month.

    The hours of an absence, or its stated working days, are spread on the
    working days it covers: two hours of eight are a quarter of a day.

    Args:
        days: Working days of the month.
        absences: The unpaid absences of the run.
        suspended: Days of the leaves that suspend the accrual.
        day_hours: Hours of a working day of the worker.

    Returns:
        The share of ``days`` absent and the days absent whole.
    """
    absent = {day: _ONE if day in suspended else _ZERO for day in days}
    for event in absences:
        held = [day for day in event.days if day in absent]
        for day in held:
            absent[day] = min(_ONE, absent[day] + _taken(event, day_hours, len(held)))
    return MonthAbsences(
        share=sum(absent.values(), _ZERO) / len(days),
        whole=frozenset(day for day, share in absent.items() if share == _ONE),
    )
