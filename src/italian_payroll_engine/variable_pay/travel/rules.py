"""The days and the amounts of the day of a trasferta."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.variable_pay.travel.agreed.rules import agreed_clause
from italian_payroll_engine.working_time.travel.mission.rules import (
    mission_daily,
    mission_share,
)
from italian_payroll_engine.working_time.travel.rules import band_hours, band_series

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from italian_payroll_engine.variable_pay.travel.models import TravelTerms
    from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance

__all__ = [
    "band_daily_amount",
    "capped",
    "discounted_daily",
    "divided_band",
    "frozen_rises",
    "mission_discount",
    "tfr_part",
    "unstated_duration",
]

_ZERO = Decimal(0)
_FEATURE = "travel_allowance"


def divided_band(
    event: TravelAllowanceEvent,
    rules: CcnlTravelAllowance,
    share: Decimal,
    monthly: Decimal,
) -> Decimal:
    """Return a band stated as a share of the daily pay.

    Autoferrotranvieri art. 20 c. 11: the diaria (50% or 15%) and the
    pernottazione (40%, or 10% with a dormitory) "sulla quota giornaliera
    della retribuzione normale", due with a diaria and a night away (c. 4).

    Returns:
        ``share``, plus the applicable overnight share on a day of a positive
        share with an overnight stay away, times ``monthly`` over the divisor.

    Raises:
        MissingRuleError: When the CCNL pays the overnight stay and the
            event does not say whether the day has one.
    """
    overnight = rules.overnight_share
    if overnight is not None and share > _ZERO:
        if event.overnight is None:
            msg = (
                "the CCNL pays the overnight stay away: state "
                "TravelAllowanceEvent.overnight"
            )
            raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
        dormitory = rules.dormitory_overnight_share
        if event.company_dormitory and dormitory is not None:
            overnight = dormitory
        share += overnight if event.overnight else _ZERO
    return money(share * monthly / (rules.bands_divisor or Decimal(1)))


def capped(
    event: TravelAllowanceEvent, terms: TravelTerms | None, daily: Decimal
) -> tuple[TravelAllowanceEvent, Decimal]:
    """Return the days of ``event`` the CCNL pays in the month, and their amount.

    Comunicazione artigianato art. 53: "per un massimo di 10 giornate
    lavorative al mese".  The trasferta events of the run before ``event``
    in the same month use the days first (the event itself, else an equal
    one, else none); the cap is per run, a later run of the month does not
    see the days of the earlier one.

    Returns:
        ``event`` and ``daily`` unchanged without a cap, a stated amount or
        days left over; else the event of the days left and ``daily``, or
        ``event`` and zero when none is left.
    """
    rules = None if terms is None else terms.resolved(event.event_date)
    event, daily = _less_sick_days(event, rules, daily)
    cap = None if rules is None else rules.max_days_per_month
    if cap is None or terms is None or event.daily_amount is not None:
        return event, daily
    events = terms.events
    index = next(
        (i for i, e in enumerate(events) if e is event),
        events.index(event) if event in events else 0,
    )
    month = (event.event_date.year, event.event_date.month)
    used = sum(
        e.days
        for e in terms.events[:index]
        if (e.event_date.year, e.event_date.month) == month
    )
    left = max(0, cap - used)
    if left >= event.days:
        return event, daily
    if not left:
        return event, _ZERO
    return replace(event, days=left, sick_days=min(event.sick_days, left)), daily


def _less_sick_days(
    event: TravelAllowanceEvent, rules: CcnlTravelAllowance | None, daily: Decimal
) -> tuple[TravelAllowanceEvent, Decimal]:
    """Return ``event`` without the days of illness past those the CCNL pays.

    Returns:
        ``event`` and ``daily`` unchanged without a limit or a day past it;
        else the event of the days left, or ``event`` and zero for none left.
    """
    limit = None if rules is None else rules.sickness_days
    if limit is None or event.daily_amount is not None:
        return event, daily
    over = max(0, event.sick_days_before + event.sick_days - limit)
    unpaid = min(over, event.sick_days)
    left = event.days - unpaid
    if not left:
        return event, _ZERO
    return replace(event, days=left, sick_days=event.sick_days - unpaid), daily


def tfr_part(
    event: TravelAllowanceEvent,
    terms: TravelTerms | None,
    gross: Decimal,
    taxable: Decimal,
    travel_hours_pay: Decimal = _ZERO,
) -> tuple[str, Decimal]:
    """Return what of the allowance enters the TFR base, and its amount.

    Returns:
        The event's choice; else, of an agreed diaria, the larger of its pay
        share and the taxable part, the pay share alone where the CCNL keeps the
        trasferta out of the TFR (Chimica art. 42, a closed list); else the CCNL's.
        The event is rejected when neither states it.
    """
    clause = agreed_clause(event, terms)
    if event.tfr_base is None and clause is not None and not event.relocation:
        share = money(gross * clause.pay_share)
        rules = None if terms is None else terms.resolved(event.event_date)
        if share > taxable or (rules is not None and rules.tfr_base == "none"):
            return "agreed_share", share
        return "above_exempt", taxable
    base = event.tfr_base or _ccnl_tfr_base(event, terms)
    if base == "travel_hours":
        return base, money(travel_hours_pay * event.days)
    return base, {"none": _ZERO, "whole": gross, "above_exempt": taxable}[base]


def _ccnl_tfr_base(event: TravelAllowanceEvent, terms: TravelTerms | None) -> str:
    rules = None if terms is None else terms.resolved(event.event_date)
    if rules is None or rules.tfr_base is None:
        msg = (
            "the CCNL states no TFR rule for the allowance (art. 2120 c.c. "
            "leaves it to the CCNL)"
        )
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature=_FEATURE,
            remediation="Pass TravelAllowanceEvent.tfr_base.",
        )
    return rules.tfr_base


def discounted_daily(
    event: TravelAllowanceEvent, rules: CcnlTravelAllowance, daily: Decimal
) -> Decimal:
    """Apply the larger applicable discount once.

    Returns:
        The rounded reduced rate, or the unchanged rate without a discount.
    """
    discount = mission_discount(event, rules)
    return money(daily * (Decimal(1) - discount)) if discount else daily


def mission_discount(
    event: TravelAllowanceEvent, rules: CcnlTravelAllowance
) -> Decimal:
    """Select the discount the travel facts trigger.

    Returns:
        The largest applicable travel discount, or zero.
    """
    return max(
        rules.habitual_discount if event.habitual_travel else _ZERO,
        rules.long_mission_discount if event.mission_over_month else _ZERO,
        rules.two_month_mission_discount if event.mission_over_two_months else _ZERO,
    )


def unstated_duration(
    event: TravelAllowanceEvent, terms: TravelTerms | None, daily: Decimal
) -> list[CalculationIssue]:
    """Explain a daily allowance paid on an assumed mission duration.

    Returns:
        One non-blocking notice when a contractual allowance was paid without
        its duration, otherwise none.
    """
    if not daily or event.mission_hours is not None or event.daily_amount is not None:
        return []
    rules = None if terms is None else terms.resolved(event.event_date)
    share = None if rules is None else rules.daily_share
    if share is None or not share.assume_mission_long_enough:
        return []
    return [
        CalculationIssue(
            code="travel_mission_duration_unstated",
            message=(
                "The travel allowance assumes the mission exceeded the contractual "
                "day. State TravelAllowanceEvent.mission_hours to check it."
            ),
            capability="travel_allowance",
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            blocks=False,
        )
    ]


def frozen_rises(
    event: TravelAllowanceEvent, rules: CcnlTravelAllowance, terms: TravelTerms
) -> Decimal:
    """Return the rises of the monthly pay the frozen diaria leaves out.

    Returns:
        Those of the level, at the hours of a part-time worker; zero without
        a freeze.
    """
    frozen = rules.bands_frozen
    if frozen is None or terms.level_code is None:
        return _ZERO
    share = Decimal(1) if terms.hourly is None else terms.hourly.day_share
    return frozen.at(terms.level_code, event.event_date) * share


def band_daily_amount(
    event: TravelAllowanceEvent, rules: CcnlTravelAllowance, terms: TravelTerms
) -> Decimal:
    """Resolve the duration band and the applicable mission discount.

    Returns:
        The discounted daily amount, or zero below the first band; the part
        of a day where the CCNL pays the mission as a whole.

    Raises:
        MissingRuleError: When the exact mission duration is unpriced.
    """
    hours = band_hours(event, rules)
    band = rules.band_of(hours)
    if (
        band is None
        and rules.mission_duration
        and any(
            span.hours_from_exclusive and hours == span.hours_from
            for span in rules.bands
        )
    ):
        msg = "the CCNL does not state an allowance at this exact mission duration"
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    if band is None:
        return _ZERO
    series = band_series(band, event)
    with rule_scope(ruleset=terms.ruleset, feature=_FEATURE):
        daily = series.value_at(event.event_date)
    if rules.bands_divisor is not None:
        monthly = terms.monthly("pay", rules.bands_excluded) - frozen_rises(
            event, rules, terms
        )
        daily = divided_band(event, rules, daily, monthly)
    daily = mission_daily(event, rules.mission_diaria, daily)
    daily = discounted_daily(event, rules, daily)
    if rules.mission_day_hours is None:
        return daily
    return mission_share(event, hours, rules.mission_day_hours, daily)
