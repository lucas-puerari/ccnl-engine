"""The notice of a holiday on the weekly rest day that is banked, not paid.

UNEBA art. 54: "In caso di coincidenza di una delle predette festività con il
giorno di riposo settimanale non domenicale la lavoratrice ed il lavoratore
avranno diritto all'accantonamento in <Banca Ore> [...] di un giorno di riposo
retribuito", while on a Sunday every worker has a further day of pay.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.compensation.proration.rules import SUNDAY
from ccnl_engine.compensation.sunday_holiday.ccnl_days import day_of
from ccnl_engine.compensation.sunday_holiday.coincidence import PATRON, patron_holiday
from ccnl_engine.compensation.sunday_holiday.rest import RestDays
from ccnl_engine.compensation.sunday_holiday.rules import employed
from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    import datetime as dt

    from ccnl_engine.compensation.sunday_holiday.models import SundayHolidayPay
    from ccnl_engine.period.context.services import RunContext

__all__ = ["REST_DAY_BANKED", "banked_day_issue"]

#: Notice of a holiday on the rest day that the run leaves to the bank of hours.
REST_DAY_BANKED = "holiday_rest_day_banked"


def _banked(ctx: RunContext, clause: SundayHolidayPay) -> list[dt.date]:
    """Return the listed holidays of the month on the weekly rest day.

    Returns:
        The days in order; none for a worker who rests on Sunday.
    """
    rest = RestDays(
        ctx.request.weekly_rest_day.number,
        getattr(ctx.request, "weekly_rest_days", None),
    )
    if rest.dates is None and rest.weekday == SUNDAY:
        return []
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
        and rest.falls_on(day)
        and code in clause.holidays
        and employed(ctx, day)
    })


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
