"""Supplement of a band paid per day on the daily quota of the monthly pay.

A band paid per day (``SupplementBand.per_day``) pays its rate as a share of
the daily quota of the monthly pay elements of its base, once for the day of
the event whatever the hours worked.  Vigilanza ASSIV, servizi fiduciari
art. 14: the worker called on the weekly rest day "avrà diritto oltre al
recupero delle giornata di riposo, ad un compenso pari al 10% della quota
giornaliera della normale retribuzione", 15% when the rest is recovered
after seven consecutive days of work.

The daily quota is the monthly elements over the daily divisor of the CCNL
absence rule (``work_rules.absence_rules``), which the run has already set
for the full-time week of the employment (art. 10: "22 o 26 per la
determinazione della retribuzione giornaliera").  The engine derives it only
from a verified absence rule of a daily method (22, 25, 26 or 30 days) and
for a full-time worker: the day of a part-time worker is not a quota of the
full-time month.  Every refusal names its reason.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.policies import RULE_PATH, verified_rules
from ccnl_engine.absence.unit.rules import DAILY_DIVISORS
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.working_time.hourly.policies import BASE_PATH
from ccnl_engine.working_time.hourly.validators import reject_underived

if TYPE_CHECKING:
    from ccnl_engine.absence.models import DailyDivisorMethod
    from ccnl_engine.event.facade import (
        HolidayWorkEvent,
        NightShiftEvent,
        ShiftWorkEvent,
    )
    from ccnl_engine.working_time.hourly.policies import HourlyBase, HourlyTerms
    from ccnl_engine.working_time.supplement.models import SupplementBand

__all__ = ["DailyQuota", "day_pay"]

_ZERO = Decimal(0)


@dataclass(frozen=True)
class DailyQuota:
    """The daily quota a band paid per day is a share of.

    Attributes:
        method: Daily method of the CCNL absence rule for the worker's week.
        divisor: Days of one monthly pay of that method.
        base: The monthly pay elements divided, from the hourly base.
    """

    method: DailyDivisorMethod
    divisor: Decimal
    base: HourlyBase

    @property
    def quota(self) -> Decimal:
        """The monthly elements over the daily divisor, unrounded."""
        return self.base.monthly / self.divisor

    def inputs(self, terms: HourlyTerms) -> dict[str, Decimal | str]:
        """Return the decision inputs that show how the quota was built.

        Returns:
            The elements and their sum, the daily method, divisor and rule,
            the quota and the hourly base rule the elements come from.
        """
        return {
            "per_day": "true",
            "hourly_base_method": self.base.method.value,
            **{f"daily_base[{name}]": amount for name, amount in self.base.components},
            "daily_base_monthly": self.base.monthly,
            "daily_divisor_method": self.method.value,
            "daily_divisor": self.divisor,
            "daily_divisor_rule": terms.rule_of(RULE_PATH),
            "daily_quota": self.quota,
            "individual_elements": self.base.individual,
            "hourly_base_rule": terms.rule_of(BASE_PATH),
        }


def day_pay(
    event: NightShiftEvent | HolidayWorkEvent | ShiftWorkEvent,
    band: SupplementBand,
    rate: Decimal,
    terms: HourlyTerms,
    where: tuple[str, str],
) -> tuple[Decimal, DailyQuota]:
    """Return the supplement of a band paid per day and its daily quota.

    Args:
        event: The event; one event is one day.
        band: The band, paid per day.
        rate: Its rate on the event date.
        terms: What the pay elements and the absence rule are read from.
        where: The caller field and the capability, named in a rejection.

    Returns:
        ``rate * monthly elements / daily divisor``, rounded to cents, less
        the hours of the event for a ``day_minimum``, and the quota.  The
        event is rejected (``reject_underived``) when the worker is part
        time, the absence rule is not verified or not of a daily method, or
        the pay elements cannot be derived.
    """
    field, feature = where
    day = event.event_date
    if terms.part_time:
        reject_underived(
            field,
            feature,
            day,
            f"the CCNL band {band.code} pays a share of the daily quota of the "
            "full-time month, which is not the day of a part-time worker",
        )
    rules = verified_rules(terms, day)
    if isinstance(rules, str):
        reject_underived(field, feature, day, rules)
    method = rules.daily_divisor_method
    divisor = DAILY_DIVISORS.get(method)
    if divisor is None:
        reject_underived(
            field,
            feature,
            day,
            f"the CCNL ({terms.ruleset}) sets the daily quota by {method.value}, "
            f"which the band {band.code} paid per day is not derived from",
        )
    base = terms.base(
        day,
        field,
        feature,
        band.base,
        excluded=band.base_excluded,
        supplement=not band.premium_on_actual_pay,
    )
    if base.direct:
        reject_underived(
            field,
            feature,
            day,
            f"the CCNL ({terms.ruleset}) prints an hourly minimum and no "
            f"monthly pay the band {band.code} takes the daily quota of",
        )
    quota = DailyQuota(method, divisor, base)
    owed = rate * quota.quota
    if band.day_minimum:
        owed = max(owed - (event.hours or _ZERO) * base.hour_rate, _ZERO)
    return money(owed), quota
