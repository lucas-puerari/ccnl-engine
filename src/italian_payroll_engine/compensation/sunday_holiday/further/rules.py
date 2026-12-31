"""The days a CCNL pays once more that are not a holiday on the weekly rest.

Portieri art. 79: "La stessa giornata di retribuzione contrattuale [...]
dovrà essere corrisposta ai lavoratori assenti per malattia [...] nelle
stesse giornate di festività" (c. 4), and to who is "chiamato a prestare
servizio in una delle quattro giornate (S. Giuseppe, Ascensione, Corpus
Domini e S. Pietro e Paolo) non più festivi agli effetti civili, spetterà,
oltre al trattamento economico mensile, la normale paga in denaro (1/26
[...])" (nota a verbale, from the agreement of 30 June 1988).

A former festivity is a working day like the others: it is served unless the
run says otherwise.
"""

from __future__ import annotations

import datetime as dt
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.month.room.rules import absent_days, suspended_days
from italian_payroll_engine.compensation.proration.rules import SUNDAY
from italian_payroll_engine.compensation.sunday_holiday.ccnl_days.rules import day_of
from italian_payroll_engine.compensation.sunday_holiday.coincidence.rules import (
    PATRON,
    patron_holiday,
)
from italian_payroll_engine.compensation.sunday_holiday.rules import employed, sundays
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.rest_day.models import RestDays
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.working_time.inputs import HolidayWorkEvent

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from italian_payroll_engine.calendar.holiday.models import NationalHolidays
    from italian_payroll_engine.compensation.sunday_holiday.models import (
        SundayHolidayPay,
    )
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["FORMER_DAY_PAID", "ferie_dates", "former_day_issue", "further_days"]

#: Notice of a former festivity taken as served.
FORMER_DAY_PAID = "former_festivity_paid"
_SATURDAY = 5
_FIVE_DAYS = 5
_DAY = dt.timedelta(days=1)

type _Found = list[tuple[str, dt.date]]


def ferie_dates(
    events: Iterable[object], calendar: NationalHolidays
) -> frozenset[dt.date]:
    """Return the dates the ferie of ``events`` cover.

    Returns:
        From the first day of each leave, as many days from Monday to
        Saturday that are no national holiday as it has days of ferie.
    """
    dates: set[dt.date] = set()
    for event in events:
        if not isinstance(event, LeaveTakenEvent) or event.bucket is not (
            LeaveBucket.FERIE
        ):
            continue
        day, left = event.event_date, event.quantity
        while left > 0:
            if day.weekday() != SUNDAY and not calendar.is_holiday(day):
                dates.add(day)
                left -= 1
            day += _DAY
    return frozenset(dates)


def _month(ctx: RunContext) -> tuple[dt.date, dt.date]:
    period = ctx.request.period_id
    first = dt.date(period.year, period.month, 1)
    return first, (first + 31 * _DAY).replace(day=1) - _DAY


def _patron(ctx: RunContext) -> dt.date | None:
    declared = ctx.contract.ccnl.parameters.employer_options
    stated = patron_holiday(declared, ctx.request.employer)
    return None if stated is None else day_of(stated, ctx.request.period_id.year)


def _sick_days(ctx: RunContext) -> frozenset[dt.date]:
    """Return the days of a sickness in the month of the run.

    Returns:
        Every calendar day of the episodes.
    """
    month = _month(ctx)
    found = (
        suspended_days(event, month)
        for event in ctx.request.events
        if isinstance(event, SicknessEpisode)
    )
    return frozenset().union(*found)


def _worked_weekday(ctx: RunContext, day: dt.date) -> bool:
    """Return whether ``day`` is a working day of the week of the worker.

    Returns:
        A day with hours in ``Employment.work_pattern``; without one, any day
        but the weekly rest, and the Saturday of a week of five days.
    """
    request = ctx.request
    pattern = request.work_pattern
    hours = None if pattern is None else pattern.weekday_hours
    if hours is not None:
        return bool(hours[day.weekday()])
    if day.weekday() == _SATURDAY and request.full_time_week_days == _FIVE_DAYS:
        return False
    return not RestDays.of(request).falls_on(day)


def _former(ctx: RunContext, clause: SundayHolidayPay) -> _Found:
    """Return the former festivities of the month the worker serves on.

    Returns:
        Each code and date, but the patron saint day (29 June in Rome), a day
        without work and a day of absence or of ferie.
    """
    month = _month(ctx)
    events = ctx.request.events
    ferie = ferie_dates(events, ctx.repo.load_national_holidays())
    away = _sick_days(ctx) | absent_days(events, month) | ferie
    patron = _patron(ctx)
    dated = ((code, day_of(code, month[0].year)) for code in clause.former_days)
    paid = (
        {event.event_date for event in events if isinstance(event, HolidayWorkEvent)}
        if clause.former_days_on_request
        else None
    )
    return [
        (code, day)
        for code, day in dated
        if month[0] <= day <= month[1]
        and (paid is None or day in paid)
        and day != patron
        and day not in away
        and employed(ctx, day)
        and _worked_weekday(ctx, day)
    ]


def _in_sickness(ctx: RunContext, clause: SundayHolidayPay) -> _Found:
    """Return the holidays of the month in a sickness, paid once more.

    Returns:
        Each code and date, once for two holidays of the same day, but those
        the clause already pays because they fall on the weekly rest.
    """
    sick = _sick_days(ctx)
    year = ctx.request.period_id.year
    dated = [(h.day, h.on(year)) for h in ctx.repo.load_national_holidays().holidays]
    dated.append((PATRON, _patron(ctx)))
    paid = {day for _, day in sundays(ctx)}
    found = {
        day: code
        for code, day in dated
        if day is not None
        and day in sick
        and day not in paid
        and code in clause.holidays
        and employed(ctx, day)
    }
    return [(code, day) for day, code in found.items()]


def _crossed(
    ctx: RunContext, event: LeaveTakenEvent, *, holidays_consume_days: bool
) -> Iterator[dt.date]:
    """Yield the days a leave goes through, holidays and rests included.

    Yields:
        Each day from the first until the days of leave are used up. Only
        scheduled days use a unit; holidays do too when the clause says they
        do not lengthen the leave.
    """
    calendar = ctx.repo.load_national_holidays()
    day, left = event.event_date, event.quantity
    while left > 0:
        yield day
        if _worked_weekday(ctx, day) and (
            holidays_consume_days or not calendar.is_holiday(day)
        ):
            left -= 1
        day += _DAY


def _in_ferie(ctx: RunContext, clause: SundayHolidayPay) -> _Found:
    """Return listed weekday holidays inside a span of annual leave.

    Returns:
        A holiday crossed while consuming the requested number of ferie days,
        once per date, excluding holidays already paid on the weekly rest.
    """
    year = ctx.request.period_id.year
    first, last = _month(ctx)
    rest_paid = {day for _, day in sundays(ctx)}
    listed = {
        holiday.on(year): holiday.day
        for holiday in ctx.repo.load_national_holidays().holidays
        if holiday.day in clause.holidays
    }
    crossed = {
        day
        for event in ctx.request.events
        if isinstance(event, LeaveTakenEvent) and event.bucket is LeaveBucket.FERIE
        for day in _crossed(
            ctx, event, holidays_consume_days=clause.ferie_holidays_consume_days
        )
    }
    return [
        (listed[day], day)
        for day in sorted(crossed & listed.keys())
        if first <= day <= last
        and day.weekday() != SUNDAY
        and day not in rest_paid
        and employed(ctx, day)
    ]


def further_days(ctx: RunContext, clause: SundayHolidayPay | None) -> _Found:
    """Return the days of the month the clause pays once more.

    Returns:
        The holidays inside ferie or sickness and the former festivities
        served, for a clause that names them.
    """
    if clause is None:
        return []
    found = _in_sickness(ctx, clause) if clause.paid_in_sickness else []
    if clause.paid_in_ferie:
        found += _in_ferie(ctx, clause)
    return found + (_former(ctx, clause) if clause.former_days else [])


def former_day_issue(
    ctx: RunContext, clause: SundayHolidayPay | None, capability: str
) -> CalculationIssue | None:
    """Return the notice of the former festivities taken as served.

    Returns:
        A notice that does not block, naming the days paid; ``None`` without
        one, or with a permit stated in the place of each.
    """
    if clause is None or not clause.former_days or clause.former_days_on_request:
        return None
    permits = ctx.request.holidays_as_permit
    days = [(c, d) for c, d in _former(ctx, clause) if c not in permits]
    if not days:
        return None
    listed = ", ".join(f"{day.isoformat()} ({code})" for code, day in days)
    return CalculationIssue(
        code=FORMER_DAY_PAID,
        capability=capability,
        message=(
            f"the CCNL pays a further day to who serves on {listed}, no longer a "
            "holiday of the law: the day is taken as served; state its code in "
            "PeriodFacts.holidays_as_permit when a rest day is given in its place"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )
