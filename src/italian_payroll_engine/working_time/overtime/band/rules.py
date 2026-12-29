"""The rate of an overtime band on the day of an event.

Chimica art. 3 D 17 pays the hours of a public holiday 35% more on a Saturday
and 100% more on a Sunday (``OvertimeBand.sunday_rate``).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from italian_payroll_engine.working_time.models import OvertimeBand

__all__ = ["rate_on"]

_SUNDAY = 6


def rate_on(band: OvertimeBand, day: date) -> Decimal | None:
    """Return the rate of ``band`` on ``day``.

    Returns:
        The one of a Sunday where the band sets it, else the one in force;
        ``None`` out of the validity of the band.
    """
    period = band.rate.period_at(day)
    if period is None or period.value is None:
        return None
    if band.sunday_rate is not None and day.weekday() == _SUNDAY:
        return band.sunday_rate
    return period.value
