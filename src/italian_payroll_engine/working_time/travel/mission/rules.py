"""Travel rates that vary by destination population, mission parts and length."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from italian_payroll_engine.working_time.travel.mission.models import MissionDiaria


def mission_daily(
    event: TravelAllowanceEvent, rule: MissionDiaria | None, daily: Decimal
) -> Decimal:
    """Apply the town rate and, when reported, the parts of a mission day.

    Returns:
        The daily rate before mission-length discounts. A relocation or a
        domestic event without meal or night details uses the full rate.

    Raises:
        MissingRuleError: Only one of meals and overnight is stated.
    """
    if rule is None:
        return daily
    population = event.destination_population or 0
    rates = (r for r in rule.larger_town_rates if r.population_from <= population)
    chosen = max(rates, key=lambda r: r.population_from, default=None)
    full = daily if chosen is None else chosen.amount
    if event.relocation or (event.meals is None and event.overnight is None):
        return full
    if event.meals is None or event.overnight is None:
        msg = "state both meals and overnight to calculate the partial diaria"
        raise MissingRuleError(msg, as_of=event.event_date, feature="travel_allowance")
    parts = event.meals + int(event.overnight)
    after = rule.two_thirds_after_hours
    if after is not None and (event.hours_away or Decimal(0)) > after:
        parts = max(2, parts)
    return money(full * parts / 3)


def mission_share(
    event: TravelAllowanceEvent, hours: Decimal, day_hours: Decimal, band: Decimal
) -> Decimal:
    """Return the part of the allowance of a whole mission each day takes.

    L. 836/1973 art. 1 pays the allowance "per ogni 24 ore" and, for the
    "ore residuali", art. 3 a twenty-fourth an hour, where a fraction of at
    least thirty minutes is an hour and a shorter one nothing.

    Args:
        event: The mission, whose ``days`` are the dates it touches.
        hours: The hours of the mission.
        day_hours: The hours of a whole day of mission.
        band: The amount of the band of ``hours``: of the mission up to
            ``day_hours``, of a whole day past them.

    Returns:
        The allowance of the mission over its days, not rounded: the days
        together give it back to the cent.
    """
    if hours > day_hours:
        counted = hours.quantize(Decimal(1), ROUND_HALF_UP)
        band = money(band * counted / day_hours)
    return band / event.days
