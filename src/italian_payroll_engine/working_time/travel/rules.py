"""The daily trasferta of a CCNL that pays it by meals and lodging, or by a share."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.working_time.travel.share import rules as share_rules

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.validity.rules import TimeSeries
    from italian_payroll_engine.provenance.source.models import SourceLocation
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from italian_payroll_engine.variable_pay.travel.models import TravelTerms
    from italian_payroll_engine.working_time.travel.band.models import (
        TravelAllowanceBand,
    )
    from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance
    from italian_payroll_engine.working_time.travel.quota.models import TravelQuotas
    from italian_payroll_engine.working_time.travel.share.models import TravelDailyShare

__all__ = [
    "band_hours",
    "band_series",
    "fixed_amount",
    "fuel_refund_parts",
    "overnight_amount",
    "quota_amount",
    "share_amount",
    "short_mission",
]

_FEATURE = "travel_allowance"
_ZERO = Decimal(0)
_DAY_HOURS = Decimal(24)


def fuel_refund_parts(
    event: TravelAllowanceEvent, terms: TravelTerms | None
) -> tuple[Decimal, Decimal, SourceLocation | None]:
    """Apply the contractual fuel formula and the documented exemption cap.

    Returns:
        The gross refund, exempt part and source of the formula.

    Raises:
        MissingRuleError: When the trip has no current contractual fuel formula.
    """
    day = event.event_date
    rules = None if terms is None else terms.resolved(day)
    rule = None if rules is None else rules.fuel_mileage
    if rule is None or day < rule.from_day:
        msg = "the CCNL has no fuel mileage formula for this journey"
        raise MissingRuleError(msg, as_of=day, feature=_FEATURE)
    assert event.fuel_mileage is not None
    assert event.distance_km is not None
    gross, exempt = rule.refund(event.distance_km, event.fuel_mileage)
    return gross, exempt, rule.provenance.location


def quota_amount(
    event: TravelAllowanceEvent, quotas: TravelQuotas, ruleset: str
) -> Decimal:
    """Return the daily amount of a CCNL that pays by meals and lodging.

    Returns:
        Zero for a day not past ``above_hours``; the band of the hours away
        when board and lodging are agreed in kind and the CCNL has bands
        for it; else the whole trasferta for two meals and the overnight
        stay in Italy, or each meal and the overnight stay at their quotas.

    Raises:
        MissingRuleError: When the event does not state a fact the amount
            depends on, or is abroad, for which the CCNL sets no amount.
    """
    if quotas.above_hours is not None:
        _require(event, "hours_away", "the hours of service away")
        if (event.hours_away or _ZERO) <= quotas.above_hours:
            return _ZERO
    if quotas.in_kind_bands:
        _require(event, "board_in_kind", "whether board and lodging are in kind")
        if event.board_in_kind:
            return _in_kind_amount(event, quotas, ruleset)
    if event.meals is None or event.overnight is None:
        msg = "the CCNL pays the trasferta by meals and lodging: state them"
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    meal, overnight = _quota_series(event, quotas)
    day = event.event_date
    with rule_scope(ruleset=ruleset, feature=_FEATURE):
        breakfast = _breakfast_quota(event, quotas)
        whole = None if event.abroad else quotas.whole
        if whole is not None and event.meals == 2 and event.overnight:
            return breakfast + quotas.raised(whole.value_at(day), event)
        night = overnight.value_at(day) if event.overnight else _ZERO
        per_meal = quotas.raised(meal.value_at(day), event)
        return breakfast + per_meal * event.meals + quotas.raised(night, event)


def _breakfast_quota(event: TravelAllowanceEvent, quotas: TravelQuotas) -> Decimal:
    """Price a separate breakfast quota, when the event records one.

    Returns:
        The daily breakfast quota or zero if none was taken.

    Raises:
        MissingRuleError: When the trip has no contractual breakfast rate.
    """
    if not event.breakfast:
        return _ZERO
    if quotas.breakfast is None or event.abroad:
        msg = "the CCNL sets no breakfast quota for this trip"
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    return quotas.raised(quotas.breakfast.value_at(event.event_date), event)


def _quota_series(
    event: TravelAllowanceEvent, quotas: TravelQuotas
) -> tuple[TimeSeries, TimeSeries]:
    """Return the meal and overnight quotas of the place of the trasferta.

    Returns:
        Those abroad for a trasferta abroad, else those in Italy.

    Raises:
        MissingRuleError: When the trasferta is abroad and the CCNL sets no
            quotas for it.
    """
    if not event.abroad:
        return quotas.meal, quotas.overnight
    if quotas.abroad_meal is None or quotas.abroad_overnight is None:
        msg = "the CCNL sets no quotas for a trasferta abroad: state daily_amount"
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    return quotas.abroad_meal, quotas.abroad_overnight


def _in_kind_amount(
    event: TravelAllowanceEvent, quotas: TravelQuotas, ruleset: str
) -> Decimal:
    """Return the band of the hours away paid with board and lodging in kind.

    Returns:
        The amount of the span of ``hours_away``, in Italy or abroad; zero
        below the first span.
    """
    _require(event, "hours_away", "the hours away of each day")
    hours = event.hours_away or _ZERO
    band = next((b for b in quotas.in_kind_bands if b.holds(hours)), None)
    if band is None:
        return _ZERO
    series = band_series(band, event)
    with rule_scope(ruleset=ruleset, feature=_FEATURE):
        return series.value_at(event.event_date)


def share_amount(
    event: TravelAllowanceEvent,
    share: TravelDailyShare,
    monthly: Decimal,
    *,
    rota: str | None = None,
    discount: Decimal = _ZERO,
) -> Decimal:
    """Return the diaria of a share of the daily pay.

    The rule can apply the mission discount to the unrounded daily entitlement.

    Returns:
        ``rate`` (``abroad_rate`` abroad, ``partial_rate`` for a day of
        less than 24 hours past ``partial_from_hours``, nothing below it)
        times ``monthly`` (less ``no_overnight_deduction`` without an
        overnight stay) over the divisor, less the discount of a day
        without an overnight stay; zero when the hiring letter provides for
        the travel and the CCNL then pays none; times the quotas of the
        mission when the CCNL counts them; nothing for a day with an
        overnight stay of a CCNL that pays the day trips only.  An event that does not
        state a fact the diaria depends on (``agreed_at_hiring``,
        ``overnight``, ``hours_away``) is rejected by :func:`_require`.
    """
    if share.hiring_letter_exempts:
        _require(event, "agreed_at_hiring", "whether the hiring letter provides for it")
        if event.agreed_at_hiring:
            return _ZERO
    short = share_rules.short_trip(event, share, monthly, rota=rota)
    if short is not None or share.overnight_pays_none:
        return _discount_share(share, short or _ZERO, discount)
    monthly = _deduct_lodging(event, share, monthly)
    daily = _rate(event, share) * monthly / share.divisor
    if share.mission_quotas is not None:
        daily *= share_rules.mission_quotas(event, share.mission_quotas)
    if share.no_overnight_discount:
        _require(event, "overnight", "whether the day has an overnight stay away")
        if not event.overnight:
            daily *= Decimal(1) - share.no_overnight_discount
    return _discount_share(
        share, daily + _second_day_amount(event, share, monthly), discount
    )


def _discount_share(
    share: TravelDailyShare, daily: Decimal, discount: Decimal
) -> Decimal:
    """Apply the mission discount at the stage set by the daily-share rule.

    Returns:
        The daily entitlement in cents after the discount.
    """
    base = daily if share.discount_before_rounding else money(daily)
    return money(base * (1 - discount))


def _deduct_lodging(
    event: TravelAllowanceEvent, share: TravelDailyShare, monthly: Decimal
) -> Decimal:
    if share.no_overnight_deduction is None:
        return monthly
    _require(event, "overnight", "whether the day has an overnight stay away")
    return monthly if event.overnight else monthly - share.no_overnight_deduction


def _second_day_amount(
    event: TravelAllowanceEvent, share: TravelDailyShare, monthly: Decimal
) -> Decimal:
    if not (
        share.second_day_hour_rate is not None
        and event.overnight
        and event.mission_days == 2
        and event.mission_day == 2
    ):
        return _ZERO
    _require(event, "worked_hours", "the hours worked on the second day")
    assert share.day_trip_hour_divisor is not None
    return (
        share.second_day_hour_rate
        * monthly
        * (event.worked_hours or _ZERO)
        / share.day_trip_hour_divisor
    )


def _rate(event: TravelAllowanceEvent, share: TravelDailyShare) -> Decimal:
    """Return the share of the daily pay a day of ``event`` is paid.

    Returns:
        ``habitual_rate`` for habitual travel when the CCNL sets one, else
        ``abroad_rate`` abroad, else the rate of the day of the mission
        (:func:`share_rules.day_rate`) or ``rate``; for a day of fewer than 24
        hours away, ``partial_rate`` (``habitual_rate`` for habitual
        travel) past ``partial_from_hours`` or a long mission's last fraction.
        An overriding foreign rate replaces both the habitual and partial
        rates without waiving the hours threshold.
    """
    preferred = share.habitual_rate if event.habitual_travel else None
    rate = share_rules.day_rate(event, share) or share.rate
    if event.abroad and share.abroad_rate is not None:
        rate = share.abroad_rate
        if share.abroad_rate_overrides:
            preferred = rate
    rate = preferred or rate
    if share.partial_from_hours is None or share.partial_rate is None:
        return rate
    _require(event, "hours_away", "the hours away of each day")
    hours = event.hours_away or _ZERO
    if hours >= _DAY_HOURS:
        return rate
    if hours <= share.partial_from_hours and not share_rules.last_fraction(
        event, share
    ):
        return _ZERO
    return preferred or share.partial_rate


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
            feature=_FEATURE,
            remediation=f"Pass TravelAllowanceEvent.{field}.",
        )


def short_mission(event: TravelAllowanceEvent, rules: CcnlTravelAllowance) -> bool:
    """Return whether the mission is shorter than the days the CCNL pays.

    AGIDAE Scuola art. 36 c. 2 pays the staff "impegnato per più giorni";
    c. 3 sends a one-day outing to the hours of art. 49.

    Returns:
        ``True`` when the CCNL pays only missions of ``mission_days_from``
        days and the event's spans fewer, else ``False``.  An event that
        does not state ``mission_days`` there is rejected by :func:`_require`.
    """
    if rules.mission_days_from is None:
        return False
    _require(event, "mission_days", "the calendar days of the whole mission")
    return (event.mission_days or 0) < rules.mission_days_from


def band_hours(event: TravelAllowanceEvent, rules: CcnlTravelAllowance) -> Decimal:
    """Return the hours the CCNL bands are read on.

    Returns:
        The mission hours of a CCNL with mission-duration bands, else the
        hours away of the day; zero when unstated for a single band that
        pays any hours, or for a CCNL without bands.

    Raises:
        MissingRuleError: When the event does not state them.
    """
    if rules.bands_by_distance:
        _require(event, "distance_km", "the kilometres of the trip")
        return event.distance_km or _ZERO
    hours = event.mission_hours if rules.mission_duration else event.hours_away
    if hours is None and (rules.any_hours or not rules.bands):
        return _ZERO
    if hours is None:
        msg = (
            "the CCNL requires the total mission duration in mission_hours"
            if rules.mission_duration
            else "the CCNL requires hours_away for its daily travel bands"
        )
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    return hours


def overnight_amount(
    event: TravelAllowanceEvent, rules: CcnlTravelAllowance, ruleset: str
) -> Decimal | None:
    """Return the amount of a day with an overnight stay away, if the CCNL has one.

    Returns:
        ``CcnlTravelAllowance.overnight`` for a day with an overnight stay
        in Italy; ``None`` without the amount or the stay, or abroad, and
        the day is read on the bands (Autostrade art. 80 c. 1 lett. c: 30
        euro absorb the 20 of a day over 12 hours).
    """
    if rules.overnight is None or event.abroad:
        return None
    _require(event, "overnight", "whether the day has an overnight stay away")
    if not event.overnight:
        return None
    with rule_scope(ruleset=ruleset, feature=_FEATURE):
        return rules.overnight.value_at(event.event_date)


def band_series(band: TravelAllowanceBand, event: TravelAllowanceEvent) -> TimeSeries:
    """Return the amounts of ``band`` for the place of the trasferta.

    Returns:
        The amounts abroad for a trasferta abroad, else those in Italy.

    Raises:
        MissingRuleError: When the trasferta is abroad and the CCNL sets no
            amount for it (Autostrade art. 80 c. 11: agreed each time).
    """
    if not event.abroad:
        return band.italy
    if band.abroad is None:
        msg = "the CCNL sets no amount for a trasferta abroad: state daily_amount"
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    return band.abroad


def fixed_amount(
    event: TravelAllowanceEvent,
    rules: CcnlTravelAllowance,
    ruleset: str,
    level: str | None = None,
) -> Decimal | None:
    """Return the amount of a day that bands and shares do not price.

    Returns:
        The overnight amount, else the share of the documented expenses,
        else the quotas by meals and lodging, else the amount of the level
        for a mission without an overnight stay; ``None`` when the CCNL has
        none of them, and the day is read on its bands or daily share.
    """
    amount = overnight_amount(event, rules, ruleset)
    if amount is None:
        amount = share_rules.expense_amount(event, rules)
    if amount is None:
        amount = share_rules.meal_day_amount(event, rules, ruleset)
    if amount is None and rules.quotas is not None:
        amount = quota_amount(event, rules.quotas, ruleset)
    if amount is None and rules.daily_share is not None:
        amount = share_rules.day_trip_amount(event, rules.daily_share, level)
    return amount
