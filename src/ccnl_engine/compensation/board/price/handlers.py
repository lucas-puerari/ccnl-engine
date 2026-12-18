"""Handler of the board a worker took: the price the run withholds.

The handler prices the meals and lodging of the event and records the
amount in a ``board_price`` decision; the run withholds it from the net pay
after every other line (:mod:`~ccnl_engine.compensation.board.price.services`),
so it lowers no taxable base, no withholding cap and no garnishable net.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.board.price.inputs import FEATURE
from ccnl_engine.decision.models import CalculationDecision, CalculationStatus
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.event.handlers import EventEffect, _EventHandlerCtx
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.agreement.validity.rules import TimeSeries
    from ccnl_engine.compensation.board.price.inputs import BoardTakenEvent

__all__ = ["BOARD_PRICE", "_handle_board_taken"]

#: Reason of the decision that withholds the price of the board taken.
BOARD_PRICE = "board_price_withheld"


def _ccnl_price(ccnl: CCNL | None, kind: str, day: date) -> Decimal:
    rules = None if ccnl is None else ccnl.work_rules
    prices = None if rules is None else rules.board_prices
    series: TimeSeries | None = None if prices is None else getattr(prices, kind)
    period = None if series is None else series.period_at(day)
    value = None if period is None else period.value
    if value is None:
        msg = (
            f"BoardTakenEvent: the CCNL sets no price of a {kind} on "
            f"{day.isoformat()}: state BoardTakenEvent.{kind}_price"
        )
        raise InvalidInputError(
            msg, field=f"BoardTakenEvent.{kind}_price", feature=FEATURE
        )
    return value


def _handle_board_taken(event: BoardTakenEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Price the board taken and record the amount to withhold.

    Returns:
        No item and no posting: the ``board_price`` decision with the
        amount, the counts and the unit prices.
    """
    inputs: dict[str, Decimal] = {}
    total = Decimal(0)
    for kind, count, stated in event.taken():
        price = (
            stated
            if stated is not None
            else _ccnl_price(ctx.hourly.ccnl, kind, event.event_date)
        )
        inputs[f"{kind}s"] = Decimal(count)
        inputs[f"{kind}_price"] = price
        total += price * count
    amount = money(total)
    decision = CalculationDecision(
        capability=FEATURE,
        status=CalculationStatus.FINAL,
        reason_code=BOARD_PRICE,
        rule=f"{ctx.hourly.ruleset}:{FEATURE}",
        rule_version=ctx.hourly.version,
        amount=amount,
        inputs=inputs,
    )
    return EventEffect(decisions=[decision])
