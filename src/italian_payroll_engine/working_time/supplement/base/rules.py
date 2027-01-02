"""Hourly base the band of an ordinary supplement measures its rate on."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.event.facade import ShiftWorkEvent
from italian_payroll_engine.working_time.hourly.components.rules import on_shift

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import HolidayWorkEvent, NightShiftEvent
    from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.supplement.models import SupplementBand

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
        ``None`` for a fixed amount an hour; the retribuzione di fatto holds
        the average of the commissions, and the hour of a worker on shifts
        has the divisor of the shifts or of the band, where the CCNL has one.  A
        base of the maggiorazione alone keeps the rest of the pay for the hours.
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
        individual_codes=band.individual_codes,
        supplement=not actual,
        overtime=band.on_overtime_hour,
    )
    if band.base_of_premium:
        whole = terms.base(event.event_date, field, feature)
        base = replace(base, hour_only=whole.monthly - base.monthly)
    in_shift = isinstance(event, ShiftWorkEvent) or getattr(
        event, "in_periodic_shift", None
    )
    base = on_shift(base, terms.supplements, in_shift=bool(in_shift))
    if band.shift_divisor is not None and not band.per_shift:
        divisor = Decimal(band.shift_divisor)
        base = replace(base, rate=base.monthly / divisor, divisor=divisor)
    return base.plus("commission_average", terms.commission) if actual else base
