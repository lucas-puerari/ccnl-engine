"""Supplement of a band paid for each turn worked.

A band paid per turn (``SupplementBand.per_shift``) pays its rate, an
amount, for each turn of the event (scuola Tabella E1.8).  A band with a
``shift_divisor`` pays instead a share of the monthly base salary of the
level over that divisor for each turn: Igiene ambientale art. 32 lett. g,
"un'indennità pari al 3,65 % della sola retribuzione base parametrale
mensile del livello di appartenenza", "corrisposte nella misura di 1/22 del
loro valore mensile, in caso di tre turni su 24 ore".
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.working_time.hourly.validators import (
    Unstated,
    reject_underived,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import (
        HolidayWorkEvent,
        NightShiftEvent,
        ShiftWorkEvent,
    )
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
    from italian_payroll_engine.working_time.supplement.models import SupplementBand

_HALF = Decimal("0.5")

__all__ = ["shift_pay"]


def _turns(
    event: NightShiftEvent | HolidayWorkEvent | ShiftWorkEvent, band: SupplementBand
) -> Decimal | int | None:
    """Return the turns of ``event`` as ``band`` counts them.

    Returns:
        The turns stated, ``None`` without; for a band with ``half_day_hours``
        one, or half of one for fewer hours.
    """
    if band.half_day_hours is None:
        return getattr(event, "shifts", None)
    # The event validation requires the hours when the amount is not stated.
    return _HALF if (event.hours or 0) < band.half_day_hours else 1


def shift_pay(
    event: NightShiftEvent | HolidayWorkEvent | ShiftWorkEvent,
    band: SupplementBand,
    rate: Decimal,
    terms: HourlyTerms,
    where: tuple[str, str],
) -> tuple[Decimal, Decimal]:
    """Return the supplement of a band paid per turn and the turns.

    Args:
        event: The event; it states the turns (``shifts``).
        band: The band, paid per turn.
        rate: Its rate on the event date.
        terms: What the base salary of the worker is read from.
        where: The caller field and the capability, named in a rejection.

    Returns:
        ``rate * turns``, or ``rate * base salary / shift_divisor * turns``
        for a band with a divisor, adjusted by the worked-day hours share and
        rounded to cents; and the turns. The
        event is rejected when it states no turns, or the base salary of the
        worker is not known.

    Raises:
        InvalidInputError: When the stated hours exceed the maximum per turn.
    """
    field, feature = where
    day = event.event_date
    shifts = _turns(event, band)
    if shifts is None:
        name = f"{type(event).__name__}.shifts"
        why = f"the CCNL band {band.code} pays the turn and {name} is not stated"
        reject_underived(field, feature, day, Unstated(name, why))
    turns = Decimal(shifts)
    limit = band.maximum_shift_hours
    if limit is not None and (event.hours is None or event.hours > turns * limit):
        name = f"{type(event).__name__}.hours"
        why = f"the CCNL band {band.code} allows at most {limit} hours per turn"
        raise InvalidInputError(
            why,
            field=name,
            feature=feature,
            remediation="State eligible hours per turn",
        )
    divisor = band.shift_divisor
    share = terms.turn_hours_share
    if divisor is None:
        return money(rate * turns * share), turns
    chain = terms.chain
    if chain is None:
        reason = f"the base salary of the worker on {day} is not known"
        reject_underived(field, feature, day, reason)
    return money(rate * chain.base / divisor * turns * share), turns
