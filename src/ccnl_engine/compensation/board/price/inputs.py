"""The meals and lodging a worker took from the employer in a month."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from ccnl_engine.errors import InvalidInputError
from ccnl_engine.validators import require_date, require_decimal, require_int

__all__ = ["BOARD_KINDS", "BoardTakenEvent"]

FEATURE = "board_price"
#: The kinds of board, in the order the event states them.
BOARD_KINDS = ("meal", "breakfast", "overnight")


@dataclass(frozen=True, slots=True)
class BoardTakenEvent:
    """Meals, breakfasts and overnight stays a worker took and pays for.

    The engine withholds their CCNL price from the net pay of the run
    (:mod:`~ccnl_engine.compensation.board.price.services`).

    Attributes:
        event_date: A day of the month they were taken in.
        meals: Meals (pranzo or cena) taken.
        breakfasts: Breakfasts taken.
        overnights: Overnight stays taken.
        meal_price: Price of a meal the employer applies in place of the
            CCNL one, as a higher provincial or company price the CCNL
            keeps (Turismo Allegato 1, nota a verbale; FIPE Allegato C c.
            2); ``None`` takes the CCNL price.
        breakfast_price: The same for a breakfast.
        overnight_price: The same for an overnight stay.

    Raises:
        InvalidInputError: When a count is negative, all counts are zero,
            or a price is not above zero.
    """

    event_date: date
    meals: int = 0
    breakfasts: int = 0
    overnights: int = 0
    meal_price: Decimal | None = None
    breakfast_price: Decimal | None = None
    overnight_price: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        require_date(self.event_date, "BoardTakenEvent.event_date", feature=FEATURE)
        for name in ("meals", "breakfasts", "overnights"):
            field = f"BoardTakenEvent.{name}"
            require_int(getattr(self, name), field, feature=FEATURE, minimum=0)
        if not self.meals + self.breakfasts + self.overnights:
            msg = "BoardTakenEvent states no meal, breakfast or overnight stay"
            raise InvalidInputError(msg, field="BoardTakenEvent", feature=FEATURE)
        for kind in BOARD_KINDS:
            require_decimal(
                getattr(self, f"{kind}_price"),
                f"BoardTakenEvent.{kind}_price",
                feature=FEATURE,
                positive=True,
                optional=True,
            )

    def taken(self) -> tuple[tuple[str, int, Decimal | None], ...]:
        """Return each kind of board taken, with its count and stated price.

        Returns:
            ``(kind, count, price)`` for every kind with a count above zero.
        """
        counts = (self.meals, self.breakfasts, self.overnights)
        return tuple(
            (kind, count, getattr(self, f"{kind}_price"))
            for kind, count in zip(BOARD_KINDS, counts, strict=True)
            if count
        )
