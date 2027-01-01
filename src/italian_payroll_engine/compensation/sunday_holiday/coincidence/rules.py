"""Additional national-holiday dates paid by a CCNL coincidence clause."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.employer.option.models import PATRON_HOLIDAY, PATRON_PERMITS
from italian_payroll_engine.employer.option.rules import option_choice
from italian_payroll_engine.employment.rest_day.models import RestDays

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.calendar.holiday.models import NationalHoliday
    from italian_payroll_engine.compensation.sunday_holiday.models import (
        SundayHolidayPay,
    )
    from italian_payroll_engine.employer.inputs import EmployerProfile
    from italian_payroll_engine.employer.option.models import EmployerOption
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def unworked_weekdays(
    clause: SundayHolidayPay | None, request: PeriodCalculationRequest
) -> frozenset[int]:
    """Return the weekdays a holiday is paid on because no hours fall on them.

    Lavoro domestico art. 16 c. 2 pays a worker by the hour every holiday,
    "indipendentemente dal fatto che in tali giornate fosse prevista, o meno,
    la prestazione lavorativa".

    Returns:
        The days from Monday (0) to Saturday (5) without hours in the
        pattern, for a level of :attr:`SundayHolidayPay.unworked_day_levels`;
        empty when the hours of each day are not stated.
    """
    if clause is None or request.level_code not in clause.unworked_day_levels:
        return frozenset()
    pattern = request.work_pattern
    hours = None if pattern is None else pattern.weekday_hours
    return frozenset(i for i, h in enumerate((hours or ())[:6]) if not h)


def extra_day(
    clause: SundayHolidayPay | None,
    holiday: NationalHoliday,
    day: date,
    dated: list[tuple[NationalHoliday, date | None]],
    rest_day: RestDays,
    unworked: frozenset[int] = frozenset(),
) -> bool:
    """Return whether a clause additionally pays this Saturday or overlap.

    Returns:
        False on a non-Sunday compensatory rest day when the clause excludes
        it; otherwise whether a listed holiday falls on a Saturday, on
        another national-calendar holiday or on an ``unworked`` weekday.
    """
    if clause is None or holiday.day not in clause.holidays:
        return False
    if (
        clause.exclude_compensatory_rest_day
        and day.weekday() != 6
        and rest_day.falls_on(day)
    ):
        return False
    return (
        day.weekday() in unworked
        or (clause.on_saturday and day.weekday() == 5)
        or (
            clause.on_coincident_holiday
            and any(
                other_day == day and other is not holiday for other, other_day in dated
            )
        )
    )


#: Code of the employer's local patron saint holiday in a clause's list.
PATRON = "patron"


def patron_holiday(
    declared: Mapping[str, EmployerOption], employer: EmployerProfile
) -> str | None:
    """Return the patron saint day of the employer when it is a holiday.

    Logistica Confetra art. 60 c. 7 lets the employer replace the patron
    saint holiday of the travelling staff with paid permits
    (:data:`~italian_payroll_engine.employer.option.models.PATRON_PERMITS`): the day
    is then a working day, whose coincidence pays nothing.

    Returns:
        ``EmployerProfile.patron_saint_day`` on a CCNL that offers no such
        option or when the choice that applies keeps the holiday; ``None``
        when the employer replaces it, or chooses nothing on an option
        without a default (the run names the missing fact apart).
    """
    choice = option_choice(declared, employer.options, PATRON_PERMITS)
    kept = PATRON_PERMITS not in declared or choice == PATRON_HOLIDAY
    return employer.patron_saint_day if kept else None


def patron_day(
    clause: SundayHolidayPay | None,
    patron: str | None,
    year: int,
    dated: list[tuple[NationalHoliday, date | None]],
    rest_day: RestDays,
    unworked: frozenset[int] = frozenset(),
) -> date | None:
    """Return the patron saint holiday when the clause pays its coincidence.

    Logistica Confetra art. 60 c. 1 b) 12) lists the patron of the place of
    work among the holidays whose fall on a Saturday, a Sunday or another
    holiday art. 60 c. 2 pays with a further day.

    Returns:
        The date of ``EmployerProfile.patron_saint_day`` in ``year`` when the
        clause lists ``patron`` and the day falls on the rest day, on an
        ``unworked`` weekday, or on a
        Saturday or another national holiday under the clause's triggers;
        ``None`` otherwise, when the patron day is not stated or when
        ``year`` has no such day.
    """
    if clause is None or PATRON not in clause.holidays or patron is None:
        return None
    month, day_of_month = (int(part) for part in patron.split("-"))
    try:
        day = date(year, month, day_of_month)
    except ValueError:  # 29 February in a non-leap year
        return None
    if rest_day.falls_on(day) or day.weekday() in unworked:
        return day
    on_saturday = clause.on_saturday and day.weekday() == 5
    coincident = clause.on_coincident_holiday and any(
        other_day == day for _, other_day in dated
    )
    return day if on_saturday or coincident else None
