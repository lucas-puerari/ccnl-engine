"""The quotas of a mission, the share of the expenses, the day by its meal."""

from __future__ import annotations

import math
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance
    from italian_payroll_engine.working_time.travel.share.models import (
        MissionQuotas,
        TravelDailyShare,
    )

__all__ = [
    "day_rate",
    "day_trip_amount",
    "expense_amount",
    "last_fraction",
    "meal_day_amount",
    "mission_quotas",
    "short_trip",
]

_ZERO = Decimal(0)
_DAY_HOURS = Decimal(24)


def _require(event: TravelAllowanceEvent, field: str, what: str) -> None:
    """Reject an event that does not state ``field``.

    Raises:
        MissingRuleError: When ``field`` is ``None``.
    """
    if getattr(event, field) is None:
        msg = f"the CCNL diaria depends on {what}, and the event does not state it"
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature="travel_allowance",
            remediation=f"Pass TravelAllowanceEvent.{field}.",
        )


def mission_quotas(event: TravelAllowanceEvent, quotas: MissionQuotas) -> Decimal:
    """Return the quotas of the diaria the hours of the mission count.

    Returns:
        None up to ``from_hours``, then one for each ``quota_hours`` begun;
        ``long_day_quotas`` for one quota past ``long_day_hours`` without an
        overnight stay (Energia art. 42: 12, 24, 15 hours and 1.5); at least
        the nights, and one more on part of a day off, when the CCNL says so.
    """
    _require(event, "mission_hours", "the hours of the whole mission")
    hours = event.mission_hours or _ZERO
    count = _ZERO
    if hours > quotas.from_hours:
        count = Decimal(math.ceil((hours - quotas.from_hours) / quotas.quota_hours))
    if quotas.long_day_hours is not None or quotas.nights_floor:
        _require(event, "overnight", "whether the mission has an overnight stay")
    long_day = quotas.long_day_hours
    if count == 1 and long_day is not None and hours > long_day and not event.overnight:
        count = quotas.long_day_quotas
    if quotas.nights_floor and event.overnight:
        _require(event, "mission_days", "the calendar days of the mission")
        count = max(count, Decimal((event.mission_days or 1) - 1))
    if quotas.rest_day_quota:
        _require(event, "rest_day_part", "whether it covers part of a day off")
        count += 1 if event.rest_day_part else 0
    return count


def expense_amount(
    event: TravelAllowanceEvent, rules: CcnlTravelAllowance
) -> Decimal | None:
    """Return the share of the documented expenses of the day, if the CCNL pays one.

    Returns:
        ``expense_share`` of ``documented_expenses`` for a day with an
        overnight stay, ``day_expense_share`` of them (the meals of a whole
        day away) or zero without one (Tabacco art. 36: "Qualora il
        servizio richieda il pernottamento fuori sede [...] più il 20% delle
        spese documentate"); ``None`` when the CCNL pays no such share.
    """
    if rules.expense_share is None:
        return None
    _require(event, "overnight", "whether the day has an overnight stay away")
    share = rules.expense_share if event.overnight else rules.day_expense_share
    if share is None:
        return _ZERO
    _require(event, "documented_expenses", "the documented board and lodging")
    return money((event.documented_expenses or _ZERO) * share)


def meal_day_amount(
    event: TravelAllowanceEvent, rules: CcnlTravelAllowance, ruleset: str
) -> Decimal | None:
    """Return the amount of a trasferta day by the meal taken away, if any.

    Returns:
        ``whole_day`` with a meal away, ``half_day`` without, zero with an
        overnight stay (a missione, refunded); ``None`` when the CCNL has no
        such amounts.
    """
    day = rules.meal_day
    if day is None:
        return None
    _require(event, "overnight", "whether the day has an overnight stay away")
    if event.overnight:
        return _ZERO
    _require(event, "meals", "the meals taken away")
    series = day.whole_day if (event.meals or 0) >= 1 else day.half_day
    with rule_scope(ruleset=ruleset, feature="travel_allowance"):
        return series.value_at(event.event_date)


def _within_contractual_day(
    event: TravelAllowanceEvent, share: TravelDailyShare, threshold: Decimal
) -> bool:
    """Check the exclusive threshold of the allowance.

    Returns:
        Whether the mission is at most the threshold; false for an unstated
        duration when the clause provisionally pays the full allowance.
    """
    hours = event.mission_hours
    if hours is None:
        if not share.assume_mission_long_enough:
            _require(event, "mission_hours", "the hours of the whole mission")
        return False
    return hours <= threshold


def short_trip(
    event: TravelAllowanceEvent,
    share: TravelDailyShare,
    monthly: Decimal,
    *,
    rota: str | None = None,
) -> Decimal | None:
    """Return the pay of a mission too short for the diaria or of a day trip.

    Returns:
        Zero for a mission of at most ``mission_from_hours``, the hourly
        share of the hours worked on a day without an overnight stay,
        ``None`` for a day paid the diaria.
    """
    threshold = share.mission_from_hours_by_rota.get(
        rota or "", share.mission_from_hours
    )
    if threshold is not None and _within_contractual_day(event, share, threshold):
        return _ZERO
    if share.day_trip_hour_rate is None or share.day_trip_hour_divisor is None:
        return None
    _require(event, "overnight", "whether the day has an overnight stay away")
    if event.overnight:
        return None
    _require(event, "worked_hours", "the hours worked on the day trip")
    hourly = monthly / share.day_trip_hour_divisor
    return money(share.day_trip_hour_rate * hourly * (event.worked_hours or _ZERO))


def day_trip_amount(
    event: TravelAllowanceEvent, share: TravelDailyShare, level: str | None
) -> Decimal | None:
    """Return the amount of a level for a mission without an overnight stay.

    Unionchimica art. 37: the table of the case of the rate (50%, 35%
    past the first month, 20% past the second or for habitual travel), for
    a mission of more than ``partial_from_hours`` (12) hours.

    Returns:
        The amount of the level and the case, zero up to the hours; ``None``
        with an overnight stay, without a table or for a level it lacks.  An
        event that does not state the overnight stay or the hours is
        rejected by :func:`_require`.
    """
    amounts = None if level is None else share.day_trip_levels.get(level)
    if amounts is None:
        return None
    _require(event, "overnight", "whether the mission has an overnight stay")
    if event.overnight:
        return None
    _require(event, "hours_away", "the hours of the mission")
    if (event.hours_away or _ZERO) <= (share.partial_from_hours or _ZERO):
        return _ZERO
    if event.habitual_travel or event.mission_over_two_months:
        return amounts.reduced
    return amounts.after_month if event.mission_over_month else amounts.whole


def day_rate(event: TravelAllowanceEvent, share: TravelDailyShare) -> Decimal | None:
    """Return the share of the daily pay of the days of the block.

    Returns:
        ``None`` without :attr:`TravelDailyShare.day_rates`; else the share
        of the last day rate begun on the first day of the block
        (``mission_day``), ``rate`` before the first.  An event that does not
        state ``mission_day`` is rejected by :func:`_require`.

    Raises:
        InvalidInputError: When the block crosses a day the share changes on.
    """
    if not share.day_rates:
        return None
    _require(event, "mission_day", "the day of the mission the block starts on")
    first = event.mission_day or 1
    last = first + event.days - 1
    rate = share.rate
    for band in share.day_rates:
        if band.from_day <= first:
            rate = band.rate
        elif band.from_day <= last:
            msg = (
                f"the diaria changes on day {band.from_day} of the mission, "
                f"inside the block of days {first}-{last}: split the event there"
            )
            raise InvalidInputError(
                msg, field="TravelAllowanceEvent.days", feature="travel_allowance"
            )
    return rate


def last_fraction(event: TravelAllowanceEvent, share: TravelDailyShare) -> bool:
    """Return whether the day is the last fraction a long mission pays whole.

    Returns:
        ``True`` when the CCNL sets :attr:`~TravelDailyShare.last_fraction_from`,
        the day reaches it and the mission lasts more than 24 hours; a day
        reaching it without ``mission_hours`` is rejected by :func:`_require`.
    """
    hours = event.hours_away
    if share.last_fraction_from is None or hours is None:
        return False
    if hours < share.last_fraction_from:
        return False
    _require(event, "mission_hours", "the hours of the whole mission")
    return (event.mission_hours or _ZERO) > _DAY_HOURS
