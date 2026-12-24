"""Hourly base the band of an ordinary supplement measures its rate on."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.event.facade import ShiftWorkEvent
from ccnl_engine.working_time.hourly.components import on_shift

if TYPE_CHECKING:
    from ccnl_engine.event.facade import HolidayWorkEvent, NightShiftEvent
    from ccnl_engine.working_time.hourly.base import HourlyBase
    from ccnl_engine.working_time.hourly.policies import HourlyTerms
    from ccnl_engine.working_time.supplement.models import SupplementBand

__all__ = ["band_base"]


def band_base(
    event: NightShiftEvent | HolidayWorkEvent | ShiftWorkEvent,
    field: str,
    feature: str,
    band: SupplementBand,
    terms: HourlyTerms,
) -> HourlyBase | None:
    """Return the hourly base ``band`` measures its rate on.

    Returns:
        ``None`` for a fixed amount an hour; with ``hour_on_ccnl_base`` the
        hour itself keeps the elements of the CCNL base; the retribuzione di fatto holds
        the average of the commissions, and the hour of a worker on shifts
        has the divisor of the shifts, where the CCNL has one.
    """
    if band.fixed_per_hour:
        return None
    actual = band.premium_on_actual_pay
    base = terms.base(
        event.event_date,
        field,
        feature,
        band.base,
        excluded=band.base_excluded,
        supplement=not actual,
        overtime=band.on_overtime_hour,
    )
    if band.hour_on_ccnl_base:
        base = base.paying(terms.base(event.event_date, field, feature))
    in_shift = isinstance(event, ShiftWorkEvent) or getattr(
        event, "in_periodic_shift", None
    )
    base = on_shift(base, terms.supplements, in_shift=bool(in_shift))
    return base.plus("commission_average", terms.commission) if actual else base
