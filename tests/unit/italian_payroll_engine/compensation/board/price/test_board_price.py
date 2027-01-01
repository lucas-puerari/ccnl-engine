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
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.board.price.handlers import (
    BOARD_PRICE,
    _ccnl_price,
)
from italian_payroll_engine.compensation.board.price.inputs import BoardTakenEvent
from italian_payroll_engine.compensation.board.price.services import (
    board_due,
    withhold_board,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_DAY = date(2026, 1, 15)


def test_a_price_before_the_series_is_missing() -> None:
    """The Turismo series starts on 1 July 2024."""
    with pytest.raises(InvalidInputError, match="2024-06-30"):
        _ccnl_price(load_ccnl("turismo-federalberghi"), "meal", date(2024, 6, 30))


@pytest.mark.parametrize(
    ("kwargs", "field"),
    [
        (
            {"event_date": datetime(2026, 4, 1, tzinfo=UTC), "meals": 1},
            "BoardTakenEvent.event_date",
        ),
        ({}, "BoardTakenEvent"),
        ({"meals": -1}, "BoardTakenEvent.meals"),
        ({"breakfasts": True}, "BoardTakenEvent.breakfasts"),
        ({"overnights": -1}, "BoardTakenEvent.overnights"),
        ({"live_in": "half_board"}, "BoardTakenEvent.live_in"),
        ({"live_in": "lodging", "meals": 2}, "BoardTakenEvent.live_in"),
        (
            {"live_in": "lodging", "live_in_charged": 1},
            "BoardTakenEvent.live_in_charged",
        ),
        (
            {"live_in": "lodging", "live_in_value": Decimal(0)},
            "BoardTakenEvent.live_in_value",
        ),
        ({"meals": 1, "live_in_charged": True}, "BoardTakenEvent.live_in_charged"),
        ({"meals": 1, "live_in_charged": False}, "BoardTakenEvent.live_in_charged"),
        ({"meals": 1, "live_in_value": Decimal(5)}, "BoardTakenEvent.live_in_value"),
        ({"lodging_months": -1}, "BoardTakenEvent.lodging_months"),
        (
            {"lodging_months": 1, "lodging_month_price": Decimal(0)},
            "BoardTakenEvent.lodging_month_price",
        ),
        ({"meals": 1, "meal_price": Decimal(0)}, "BoardTakenEvent.meal_price"),
        (
            {"breakfasts": 1, "breakfast_price": Decimal(-1)},
            "BoardTakenEvent.breakfast_price",
        ),
        (
            {"overnights": 1, "overnight_price": Decimal(0)},
            "BoardTakenEvent.overnight_price",
        ),
    ],
)
def test_the_event_rejects_an_empty_or_wrong_count(
    kwargs: dict[str, object], field: str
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


def _decision(
    capability: str, reason: str, amount: Decimal | None
) -> CalculationDecision:
    return CalculationDecision(
        capability=capability,
        status=CalculationStatus.FINAL,
        reason_code=reason,
        rule="r",
        rule_version="1",
        amount=amount,
    )


def test_only_the_board_decisions_are_due() -> None:
    """Another capability or reason, or no amount, adds nothing."""
    decisions = (
        _decision("board_price", BOARD_PRICE, Decimal("2.10")),
        _decision("board_price", BOARD_PRICE, None),
        _decision("board_price", "other", Decimal(5)),
        _decision("meal_indennity", BOARD_PRICE, Decimal(7)),
    )

    assert board_due(decisions) == Decimal("2.10")
    assert board_due(()) == Decimal(0)


def test_nothing_due_posts_nothing() -> None:
    """A zero amount: no line, no entry, no issue."""
    ctx = cast("RunContext", SimpleNamespace())

    assert withhold_board(ctx, (), Decimal(0)) == ((), (), ())


def test_no_net_left_withholds_nothing_and_reports_all() -> None:
    """A run with no net pay: no line, the whole price reported."""
    ctx = cast("RunContext", SimpleNamespace())
    items, entries, issues = withhold_board(ctx, (), Decimal("4.20"))

    assert (items, entries) == ((), ())
    assert [i.code for i in issues] == ["board_price_residual"]
    assert "4.20" in issues[0].message
