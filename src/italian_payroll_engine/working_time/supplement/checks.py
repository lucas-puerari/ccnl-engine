"""Validation shared by the night, holiday and shift supplement events."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import (
    require_bool,
    require_date,
    require_decimal,
    require_int,
    require_str,
)

__all__ = ["check_supplement"]

_ZERO = Decimal(0)
#: Hours of a month of 31 days: no event of a month can exceed them.
_HOURS_IN_A_MONTH = Decimal(31 * 24)
#: Turns of a month of 31 days, three a day.
_SHIFTS_IN_A_MONTH = 31 * 3
#: The event that a paid day off states too, with no turn worked.
_SHIFT_EVENT = "ShiftWorkEvent"


def check_supplement(
    event_date: object,
    amount: object,
    hours: object,
    event: str,
    feature: str,
    shifts: object = None,
    service: object = None,
    regular: object = None,
    third_shift_week: object = None,
) -> None:
    """Reject a supplement event without a date, or with no amount, hours or turns.

    Raises:
        InvalidInputError: When neither the amount, nor the hours, nor the
            turns are given, or one is out of its range.
    """
    require_date(event_date, f"{event}.event_date", feature=feature)
    require_decimal(
        amount,
        f"{event}.supplement_amount",
        feature=feature,
        minimum=_ZERO,
        optional=True,
    )
    require_decimal(
        hours,
        f"{event}.hours",
        feature=feature,
        positive=True,
        maximum=_HOURS_IN_A_MONTH,
        optional=True,
    )
    require_int(
        shifts,
        f"{event}.shifts",
        feature=feature,
        minimum=0 if event == _SHIFT_EVENT else 1,
        maximum=_SHIFTS_IN_A_MONTH,
        optional=True,
    )
    path = f"{event}.service"
    require_str(service, path, feature=feature, non_blank=True, optional=True)
    for name, value in (("regular", regular), ("third_shift_week", third_shift_week)):
        if value is not None:
            require_bool(value, f"{event}.{name}", feature=feature)
    if amount is None and hours is None and not shifts:
        msg = (
            f"{event} needs supplement_amount, or the hours or turns the engine "
            "derives it from"
        )
        raise InvalidInputError(msg, field=f"{event}.hours", feature=feature)
