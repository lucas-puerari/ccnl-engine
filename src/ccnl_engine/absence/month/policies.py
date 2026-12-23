"""Notice on a week stated as five days to a CCNL that divides by 26."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.absence.month.rules import week_of_five
from ccnl_engine.absence.policies import DAILY_DIVISORS
from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from datetime import date
    from decimal import Decimal

    from ccnl_engine.absence.inputs import AbsenceEvent
    from ccnl_engine.absence.policies import AbsenceQuota

__all__ = ["FIVE_DAY_WEEK", "five_day_notice"]

#: Notice of a week stated as five days to a CCNL that divides by 26.
FIVE_DAY_WEEK = "absence_week_of_five_twenty_sixths"


def five_day_notice(
    derived: Mapping[int, AbsenceEvent],
    quotas: Mapping[int, AbsenceQuota],
    limit: Callable[[int], Decimal],
    last: date,
) -> dict[int, CalculationIssue]:
    """Return the notice on weeks stated as five days under a 26 divisor.

    Args:
        derived: The absences without the caller's rate, by position.
        quotas: The quota of each.
        limit: The most the month lets them deduct when they cover a number
            of days more, the Saturdays not stated.
        last: Last employed day of the month.

    Returns:
        The notice of all of them, on the first; empty without one.
    """
    weeks = {
        i: six
        for i, quota in quotas.items()
        if quota.method is DailyDivisorMethod.BY_26
        and (six := week_of_five(derived[i], last)) is not None
    }
    if not weeks:
        return {}
    first = min(weeks)
    stated = sum(int(quotas[i].units) for i in weeks)
    counted = sum(weeks.values())
    day = quotas[first].base.monthly / DAILY_DIVISORS[DailyDivisorMethod.BY_26]
    low, high = (min(money(n * day), limit(n - stated)) for n in (stated, counted))
    message = (
        f"the CCNL deducts a day of absence at 1/26 of the month, which counts "
        f"the days from Monday to Saturday, and the absences from "
        f"{derived[first].event_date} state {stated} working days: they deduct "
        f"{low}, {counted} days with the Saturdays would deduct {high}, "
        f"{high - low} more; the days "
        "stated are right when the Saturday was worked or paid, otherwise end the "
        "absence on the Saturday (AbsenceEvent.end_date) and count it in "
        "AbsenceEvent.working_days; a payroll that withholds the hours states "
        "their rate in AbsenceEvent.hourly_rate"
    )
    issue = CalculationIssue(
        code=FIVE_DAY_WEEK,
        message=message,
        status=CalculationStatus.PROVISIONAL,
        capability="absence",
        cause=IssueCause.CONDITION,
        blocks=False,
    )
    return {first: issue}
