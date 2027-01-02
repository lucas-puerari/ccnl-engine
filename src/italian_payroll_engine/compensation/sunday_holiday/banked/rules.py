"""The notice of a holiday on the weekly rest day that is banked, not paid.

UNEBA art. 54: "In caso di coincidenza di una delle predette festività con il
giorno di riposo settimanale non domenicale la lavoratrice ed il lavoratore
avranno diritto all'accantonamento in <Banca Ore> [...] di un giorno di riposo
retribuito", while on a Sunday every worker has a further day of pay.

Mobilità Area AF art. 29.2.4 gives the day of rest on a Sunday too, but for the
civil holidays the law pays; the day lost is paid when the event of the holiday
states its hours without rest, and then there is no day to count.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.proration.rules import SUNDAY
from italian_payroll_engine.compensation.sunday_holiday.ccnl_days.rules import day_of
from italian_payroll_engine.compensation.sunday_holiday.coincidence.rules import (
    PATRON,
    patron_holiday,
)
from italian_payroll_engine.compensation.sunday_holiday.rules import employed
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.rest_day.models import RestDays
from italian_payroll_engine.working_time.inputs import HolidayWorkEvent

if TYPE_CHECKING:
    import datetime as dt

    from italian_payroll_engine.compensation.sunday_holiday.models import (
        SundayHolidayPay,
    )
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["REST_DAY_BANKED", "banked_day_issue"]

#: Notice of a holiday on the rest day that the run leaves to the bank of hours.
REST_DAY_BANKED = "holiday_rest_day_banked"


def _banked(ctx: RunContext, clause: SundayHolidayPay) -> list[dt.date]:
    """Return the listed holidays of the month on the weekly rest day.

    Returns:
        The days in order; on a Sunday only those a clause with
        ``sunday_banked`` does not pay, unless an event states the rest lost.
    """
    rest = RestDays.of(ctx.request)
    period = ctx.request.period_id
    calendar = ctx.repo.load_national_holidays().holidays
    dated = [(holiday.day, holiday.on(period.year)) for holiday in calendar]
    options = ctx.contract.ccnl.parameters.employer_options
    patron = patron_holiday(options, ctx.request.employer)
    if patron is not None:
        dated.append((PATRON, day_of(patron, period.year)))
    return sorted({
        day
        for code, day in dated
        if day is not None
        and day.month == period.month
        and code in clause.holidays
        and _rests(ctx, clause, rest, code, day)
        and employed(ctx, day)
    })


def _rests(
    ctx: RunContext, clause: SundayHolidayPay, rest: RestDays, code: str, day: dt.date
) -> bool:
    """Whether the holiday ``code`` on ``day`` gives a day of rest.

    Returns:
        ``True`` on a weekly rest day other than Sunday; on a Sunday, when the
        clause banks it, does not pay it and no event states the rest lost.
    """
    if day.weekday() != SUNDAY:
        return rest.falls_on(day)
    return (
        clause.sunday_banked
        and code not in (clause.sunday_paid or ())
        and not any(
            isinstance(event, HolidayWorkEvent)
            and event.event_date == day
            and event.unrested_hours is not None
            for event in ctx.request.events
        )
    )


def banked_day_issue(
    ctx: RunContext, clause: SundayHolidayPay | None, capability: str
) -> CalculationIssue | None:
    """Return the notice of the holidays that give a banked day of rest.

    Returns:
        A notice that does not block, naming the days; ``None`` without one,
        or for a clause that banks none.
    """
    days = _banked(ctx, clause) if clause and clause.rest_day_banked else []
    if not days:
        return None
    listed = ", ".join(day.isoformat() for day in days)
    return CalculationIssue(
        code=REST_DAY_BANKED,
        capability=capability,
        message=(
            f"the CCNL banks a paid day of rest for {listed}, a holiday on the "
            "weekly rest day: the run pays nothing for it and does not credit it; "
            "count it in the bank of hours of the worker"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )
