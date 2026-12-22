"""The hourly divisor of a regime that pays its minimum whatever the hours."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Context, Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.employment.fact.inputs import WeeklyHours

__all__ = ["flat_pay_divisor"]

#: Weeks of a month: a weekly schedule times 52 / 12 is its monthly hours.
_WEEKS_PER_MONTH = Context(prec=28).divide(Decimal(52), Decimal(12))
_CENT = Decimal("0.01")


def _with_level_flat_pay(ccnl: CCNL, level_code: str) -> CCNL:
    """Return ``ccnl`` with the flat pay of a level that has one of its own.

    The levels of the night assistance and of the night presence of domestic
    work have monthly values for conventional hours (CCNL lavoro domestico
    arts. 10 and 11, Tabelle D and E), in a CCNL whose other levels are paid
    by the weekly hours.

    Returns:
        ``ccnl`` whose ``flat_pay_max_weekly_hours`` is that of the level;
        unchanged for a level without one, or not of the CCNL.
    """
    hours = next(
        (v.flat_pay_max_weekly_hours for v in ccnl.levels if v.code == level_code), None
    )
    if hours is None:
        return ccnl
    update = {"flat_pay_max_weekly_hours": hours}
    return ccnl.model_copy(
        update={"parameters": ccnl.parameters.model_copy(update=update)}
    )


def flat_pay_divisor(
    ccnl: CCNL, weekly_hours: WeeklyHours | None, level_code: str
) -> CCNL:
    """Return ``ccnl`` with the hourly divisor of the hours actually worked.

    A regime that pays its minimum whatever the hours up to a ceiling
    (``flat_pay_max_weekly_hours``, CCNL lavoro domestico art. 14 c. 2) has
    an hourly rate of the monthly pay over the hours of the employment, not
    over those of the ceiling: the divisor becomes ``weekly_hours x 52 / 12``
    for the INPS hourly bracket, the overtime and the proration alike.  A
    level may have such a pay of its own.

    Returns:
        ``ccnl`` unchanged outside such a regime; without weekly hours, with
        its own divisor.
    """
    ccnl = _with_level_flat_pay(ccnl, level_code)
    params = ccnl.parameters
    if params.flat_pay_max_weekly_hours is None or weekly_hours is None:
        return ccnl
    hours = (weekly_hours.value * _WEEKS_PER_MONTH).quantize(
        _CENT, rounding=ROUND_HALF_UP
    )
    periods = tuple(
        p.model_copy(update={"value": hours}) for p in params.hourly_divisor.periods
    )
    divisor = params.hourly_divisor.model_copy(update={"periods": periods})
    update = {"parameters": params.model_copy(update={"hourly_divisor": divisor})}
    return ccnl.model_copy(update=update)
