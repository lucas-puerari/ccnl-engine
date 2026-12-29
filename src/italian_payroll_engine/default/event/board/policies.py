"""Defaults of the fields of :class:`~italian_payroll_engine.events.BoardTakenEvent`."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.default.models import (
    FactEnforcement,
    absence_is_fact,
    requires_fact,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.default.models import FieldDefault

__all__ = ["BOARD_DEFAULTS"]

_COUNT = "none of this kind taken; the event requires at least one kind"
_PRICE = (
    "the price the CCNL sets on the event date; a company or provincial "
    "price is a caller value, and a CCNL that sets none rejects the event"
)

_LIVE_IN = "the board is counted meal by meal, not a live-in board of the month"
_LIVE_IN_VALUE = (
    "the share of the pay the CCNL sets without local rules (Commercio art. "
    "233), with a notice; a provincial value is a caller value"
)

#: Classification of each defaulted field of the board a worker took.
BOARD_DEFAULTS: Mapping[str, FieldDefault] = {
    "BoardTakenEvent.meals": absence_is_fact(_COUNT),
    "BoardTakenEvent.breakfasts": absence_is_fact(_COUNT),
    "BoardTakenEvent.overnights": absence_is_fact(_COUNT),
    "BoardTakenEvent.lodging_months": absence_is_fact(_COUNT),
    "BoardTakenEvent.meal_price": absence_is_fact(_PRICE),
    "BoardTakenEvent.breakfast_price": absence_is_fact(_PRICE),
    "BoardTakenEvent.overnight_price": absence_is_fact(_PRICE),
    "BoardTakenEvent.lodging_month_price": absence_is_fact(_PRICE),
    "BoardTakenEvent.live_in": absence_is_fact(_LIVE_IN),
    "BoardTakenEvent.live_in_charged": requires_fact(
        "board_price",
        "event.live_in_charged",
        FactEnforcement.REPORTED,
        "a live-in board whose charge to the worker is not stated: neither "
        "withheld nor in the TFR base, with a missing_fact live_in_charged "
        "blocker",
    ),
    "BoardTakenEvent.live_in_value": absence_is_fact(_LIVE_IN_VALUE),
}
