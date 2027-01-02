"""The price of the board a worker took, withheld from the net pay.

Turismo Federalberghi Allegato 1 lett. d (renewal of 5 July 2024, p. 58):
from 1 January 2026 a lunch 1.05, a breakfast 0.19, an overnight stay 1.17.
FIPE Allegato C c. 2 (CCNL of 8 February 2018, p. 201): 0.85 plus four
increases of 0.20, 1.65 a meal from 2021.  The price "non è valutabile ai
fini contrattuali ed assicurativi": it changes no taxable base.
"""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.board.price.handlers import _ccnl_price
from italian_payroll_engine.compensation.board.price.inputs import BoardTakenEvent
from italian_payroll_engine.errors import InvalidInputError

_DAY = date(2026, 1, 15)


def test_a_price_before_the_series_is_missing() -> None:
    """The Turismo series starts on 1 July 2024."""
    with pytest.raises(InvalidInputError, match="2024-06-30"):
        _ccnl_price(load_ccnl("turismo-federalberghi"), "meal", date(2024, 6, 30))


@pytest.mark.parametrize(
    ("kwargs", "field", "message"),
    [
        (
            {"event_date": datetime(2026, 4, 1, tzinfo=UTC), "meals": 1},
            "BoardTakenEvent.event_date",
            None,
        ),
        (
            {},
            "BoardTakenEvent",
            "BoardTakenEvent states no meal, breakfast or overnight stay",
        ),
        ({"meals": -1}, "BoardTakenEvent.meals", None),
        ({"breakfasts": True}, "BoardTakenEvent.breakfasts", None),
        ({"overnights": -1}, "BoardTakenEvent.overnights", None),
        (
            {"live_in": "half_board"},
            "BoardTakenEvent.live_in",
            (
                "BoardTakenEvent.live_in must be one of "
                "['board_and_lodging', 'two_meals', 'one_meal', 'lodging']; "
                "got 'half_board'"
            ),
        ),
        (
            {"live_in": "lodging", "meals": 2},
            "BoardTakenEvent.live_in",
            (
                "BoardTakenEvent states live_in with meals, breakfasts or "
                "overnight stays: state them in two events"
            ),
        ),
        (
            {"live_in": "lodging", "live_in_charged": 1},
            "BoardTakenEvent.live_in_charged",
            None,
        ),
        (
            {"live_in": "lodging", "live_in_value": Decimal(0)},
            "BoardTakenEvent.live_in_value",
            None,
        ),
        (
            {"meals": 1, "live_in_charged": True},
            "BoardTakenEvent.live_in_charged",
            "BoardTakenEvent.live_in_charged is stated without live_in",
        ),
        (
            {"meals": 1, "live_in_charged": False},
            "BoardTakenEvent.live_in_charged",
            None,
        ),
        (
            {"meals": 1, "live_in_value": Decimal(5)},
            "BoardTakenEvent.live_in_value",
            "BoardTakenEvent.live_in_value is stated without live_in",
        ),
        ({"lodging_months": -1}, "BoardTakenEvent.lodging_months", None),
        (
            {"lodging_months": 1, "lodging_month_price": Decimal(0)},
            "BoardTakenEvent.lodging_month_price",
            None,
        ),
        ({"meals": 1, "meal_price": Decimal(0)}, "BoardTakenEvent.meal_price", None),
        (
            {"breakfasts": 1, "breakfast_price": Decimal(-1)},
            "BoardTakenEvent.breakfast_price",
            None,
        ),
        (
            {"overnights": 1, "overnight_price": Decimal(0)},
            "BoardTakenEvent.overnight_price",
            None,
        ),
    ],
)
def test_the_event_rejects_an_empty_or_wrong_count(
    kwargs: dict[str, object], field: str, message: str | None
) -> None:
    """Reject wrong counts, dates, prices and incompatible live-in fields."""
    values: dict[str, object] = {"event_date": _DAY, **kwargs}
    with pytest.raises(InvalidInputError) as error:
        BoardTakenEvent(**values)  # type: ignore[arg-type]
    assert (error.value.code, error.value.field, error.value.feature) == (
        "invalid_input",
        field,
        "board_price",
    )
    if message is not None:
        assert str(error.value) == message


@pytest.mark.parametrize(
    ("event", "expected"),
    [
        (
            BoardTakenEvent(
                _DAY,
                meals=2,
                breakfasts=3,
                overnights=5,
                lodging_months=7,
                meal_price=Decimal("1.10"),
                breakfast_price=Decimal("1.20"),
                overnight_price=Decimal("3.40"),
                lodging_month_price=Decimal(23),
            ),
            (
                ("meal", 2, Decimal("1.10")),
                ("breakfast", 3, Decimal("1.20")),
                ("overnight", 5, Decimal("3.40")),
                ("lodging_month", 7, Decimal(23)),
            ),
        ),
        (
            BoardTakenEvent(_DAY, overnights=1, meal_price=Decimal(2)),
            (("overnight", 1, None),),
        ),
        (
            BoardTakenEvent(
                _DAY,
                live_in="lodging",
                live_in_charged=False,
                live_in_value=Decimal(50),
            ),
            (),
        ),
        (BoardTakenEvent(_DAY, live_in="one_meal"), ()),
    ],
)
def test_only_counted_board_reaches_the_unit_price_handler(
    event: BoardTakenEvent,
    expected: tuple[tuple[str, int, Decimal | None], ...],
) -> None:
    """Use each count and its own explicit or deferred price, in order."""
    assert event.taken() == expected
