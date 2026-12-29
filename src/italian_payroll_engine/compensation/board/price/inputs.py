"""The meals and lodging a worker took from the employer in a month."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import (
    reject,
    require_bool,
    require_date,
    require_decimal,
    require_int,
)

__all__ = ["BOARD_KINDS", "LIVE_IN_KINDS", "STATED_VALUES", "BoardTakenEvent"]

FEATURE = "board_price"
#: The kinds of board, in the order the event states them.
BOARD_KINDS = ("meal", "breakfast", "overnight", "lodging_month")
#: The counts of the event, one for each kind.
COUNTS = ("meals", "breakfasts", "overnights", "lodging_months")
#: The board of a live-in worker a CCNL values by the month (Commercio
#: art. 233 a-d): board and lodging, board of two meals, of one meal,
#: lodging.
LIVE_IN_KINDS = ("board_and_lodging", "two_meals", "one_meal", "lodging")
#: The fields whose value stands in for the CCNL one.
STATED_VALUES = (
    "meal_price",
    "breakfast_price",
    "overnight_price",
    "lodging_month_price",
    "live_in_value",
)


@dataclass(frozen=True, slots=True)
class BoardTakenEvent:
    """Meals, breakfasts and overnight stays a worker took and pays for.

    The engine withholds their CCNL price from the net pay of the run
    (:mod:`~italian_payroll_engine.compensation.board.price.services`).  A live-in
    worker's board of the month (``live_in``) is valued by the CCNL
    (:mod:`~italian_payroll_engine.compensation.board.live_in.rules`): withheld from
    the net pay when the worker pays it, else in the TFR base as a benefit
    in kind.  One event states either the counts or ``live_in``.

    Attributes:
        event_date: A day of the month they were taken in.
        meals: Meals (pranzo or cena) taken.
        breakfasts: Breakfasts taken.
        overnights: Overnight stays taken.
        lodging_months: Months of a lodging the CCNL prices by the month
            (UNEBA art. 49: "€ 23,00 mensili per l'alloggio").
        meal_price: Price of a meal the employer applies in place of the
            CCNL one, as a higher provincial or company price the CCNL
            keeps (Turismo Allegato 1, nota a verbale; FIPE Allegato C c.
            2); ``None`` takes the CCNL price.
        breakfast_price: The same for a breakfast.
        overnight_price: The same for an overnight stay.
        lodging_month_price: The same for a month of lodging.
        live_in: The board a live-in worker takes for the whole month, one
            of :data:`LIVE_IN_KINDS`; ``None`` for counted meals.  One meal
            with lodging is no kind of the CCNL: state it as
            ``board_and_lodging`` with its ``live_in_value``.
        live_in_charged: Whether the worker pays the value of that board
            (a corrispettivo, Commercio art. 253); ``None`` means not known
            and the run has a ``missing_fact`` blocker.
        live_in_value: Monthly value a local rule sets (Commercio art. 233:
            the provincial rules in force on 30 June 1973); ``None`` takes
            the CCNL share of the pay, with a notice.

    Raises:
        InvalidInputError: When a count is negative, all counts are zero
            without ``live_in``, ``live_in`` comes with a count or is no
            kind, a live-in field comes without ``live_in``, or a price or
            value is not above zero.
    """

    event_date: date
    meals: int = 0
    breakfasts: int = 0
    overnights: int = 0
    lodging_months: int = 0
    meal_price: Decimal | None = None
    breakfast_price: Decimal | None = None
    overnight_price: Decimal | None = None
    lodging_month_price: Decimal | None = None
    live_in: str | None = None
    live_in_charged: bool | None = None
    live_in_value: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        require_date(self.event_date, "BoardTakenEvent.event_date", feature=FEATURE)
        for name in COUNTS:
            field = f"BoardTakenEvent.{name}"
            require_int(getattr(self, name), field, feature=FEATURE, minimum=0)
        counted = any(getattr(self, name) for name in COUNTS)
        if self.live_in is None:
            self._check_counted(counted)
        else:
            self._check_live_in(counted)
        for name in STATED_VALUES:
            require_decimal(
                getattr(self, name),
                f"BoardTakenEvent.{name}",
                feature=FEATURE,
                positive=True,
                optional=True,
            )

    def _check_counted(self, counted: bool) -> None:
        if not counted:
            msg = "BoardTakenEvent states no meal, breakfast or overnight stay"
            raise InvalidInputError(msg, field="BoardTakenEvent", feature=FEATURE)
        for name in ("live_in_charged", "live_in_value"):
            if getattr(self, name) is not None:
                msg = f"BoardTakenEvent.{name} is stated without live_in"
                raise InvalidInputError(
                    msg, field=f"BoardTakenEvent.{name}", feature=FEATURE
                )

    def _check_live_in(self, counted: bool) -> None:
        if self.live_in not in LIVE_IN_KINDS:
            reject(
                "BoardTakenEvent.live_in",
                f"one of {list(LIVE_IN_KINDS)}",
                self.live_in,
                feature=FEATURE,
            )
        if counted:
            msg = (
                "BoardTakenEvent states live_in with meals, breakfasts or "
                "overnight stays: state them in two events"
            )
            raise InvalidInputError(
                msg, field="BoardTakenEvent.live_in", feature=FEATURE
            )
        if self.live_in_charged is not None:
            require_bool(
                self.live_in_charged, "BoardTakenEvent.live_in_charged", feature=FEATURE
            )

    def taken(self) -> tuple[tuple[str, int, Decimal | None], ...]:
        """Return each kind of board taken, with its count and stated price.

        Returns:
            ``(kind, count, price)`` for every kind with a count above zero.
        """
        counts = tuple(getattr(self, name) for name in COUNTS)
        return tuple(
            (kind, count, getattr(self, f"{kind}_price"))
            for kind, count in zip(BOARD_KINDS, counts, strict=True)
            if count
        )
