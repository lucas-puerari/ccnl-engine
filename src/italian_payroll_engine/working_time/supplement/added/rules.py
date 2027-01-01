"""The supplement a CCNL pays on top of the band of the same work.

Gomma Plastica art. 12 c. 5: "Per ogni turno notturno prestato nell'ambito
dei turni avvicendati [...] verrà inoltre corrisposta una indennità" by
level, besides the 28% of the night shift.  Such a band (``added``) is
chosen apart from the band of the work, by the same level, role and service
rules, and its amount adds to the supplement of the event.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.working_time.hourly.validators import (
    Unstated,
    reject_underived,
)
from italian_payroll_engine.working_time.supplement.bands.rules import band_for
from italian_payroll_engine.working_time.supplement.policies import (
    SupplementEvent,
    SupplementPay,
    work_of,
)

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = ["added_supplement"]

#: Capability of each supplement event, as in the band of the work.
_FEATURES = {
    "NightShiftEvent": "night_work",
    "HolidayWorkEvent": "holiday_work",
    "ShiftWorkEvent": "shift_work",
}


def added_supplement(
    event: SupplementEvent, terms: HourlyTerms
) -> SupplementPay | None:
    """Return the supplement the CCNL adds on top of the band of the event.

    Returns:
        ``rate * shifts`` of a band paid per turn, else ``rate * hours``;
        ``None`` when no added band holds for the worker.  A band that
        needs a fact the event or the run does not state rejects the event
        (``reject_underived``).
    """
    work = work_of(event)
    if work is None:
        return None
    field = f"{type(event).__name__}.supplement_amount"
    feature = _FEATURES[type(event).__name__]
    day = event.event_date
    found = band_for(terms, work, day, getattr(event, "service", None), added=True)
    if isinstance(found, str):
        return None
    if isinstance(found, Unstated):
        reject_underived(field, feature, day, found)
    band, rate = found
    if not band.per_shift:  # the model holds an added band to a fixed amount
        hours = event.hours
        if hours is None:
            name = f"{type(event).__name__}.hours"
            why = f"the CCNL band {band.code} pays the hour and {name} is not stated"
            reject_underived(field, feature, day, Unstated(name, why))
        return SupplementPay(money(hours * rate), band, rate, hours, None)
    shifts = getattr(event, "shifts", None)
    if shifts is None:
        name = f"{type(event).__name__}.shifts"
        why = f"the CCNL band {band.code} pays the turn and {name} is not stated"
        reject_underived(field, feature, day, Unstated(name, why))
    turns = Decimal(shifts)
    return SupplementPay(money(rate * turns), band, rate, turns, None)
