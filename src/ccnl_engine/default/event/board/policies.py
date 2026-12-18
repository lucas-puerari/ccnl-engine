"""Defaults of the fields of :class:`~ccnl_engine.events.BoardTakenEvent`."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.default.models import absence_is_fact

if TYPE_CHECKING:
    from collections.abc import Mapping

    from ccnl_engine.default.models import FieldDefault

__all__ = ["BOARD_DEFAULTS"]

_COUNT = "none of this kind taken; the event requires at least one kind"
_PRICE = (
    "the price the CCNL sets on the event date; a company or provincial "
    "price is a caller value, and a CCNL that sets none rejects the event"
)

#: Classification of each defaulted field of the board a worker took.
BOARD_DEFAULTS: Mapping[str, FieldDefault] = {
    "BoardTakenEvent.meals": absence_is_fact(_COUNT),
    "BoardTakenEvent.breakfasts": absence_is_fact(_COUNT),
    "BoardTakenEvent.overnights": absence_is_fact(_COUNT),
    "BoardTakenEvent.meal_price": absence_is_fact(_PRICE),
    "BoardTakenEvent.breakfast_price": absence_is_fact(_PRICE),
    "BoardTakenEvent.overnight_price": absence_is_fact(_PRICE),
}
