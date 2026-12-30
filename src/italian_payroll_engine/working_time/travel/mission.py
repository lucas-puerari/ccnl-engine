"""Travel rates that vary by destination population and mission parts."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent


class TownRate(BaseModel):
    """Full daily allowance when the destination meets the population floor."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    population_from: int = Field(ge=1)
    amount: Decimal = Field(gt=0)


class MissionDiaria(BaseModel):
    """Town-specific supplements to the standard full-day allowance table."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    larger_town_rates: tuple[TownRate, ...] = ()
    two_thirds_after_hours: Decimal | None = Field(default=None, gt=0)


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
