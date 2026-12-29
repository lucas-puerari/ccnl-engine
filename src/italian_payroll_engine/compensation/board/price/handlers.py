"""Handler of the board a worker took: the price the run withholds.

The handler prices the meals and lodging of the event and records the
amount in a ``board_price`` decision; the run withholds it from the net pay
after every other line
(:mod:`~italian_payroll_engine.compensation.board.price.services`),
so it lowers no taxable base, no withholding cap and no garnishable net.
A live-in worker's board of the month is valued by
:mod:`~italian_payroll_engine.compensation.board.live_in.rules`: withheld the same way
when the worker pays it, else added to the TFR base.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.board.live_in.rules import live_in_value
from italian_payroll_engine.compensation.board.price.inputs import FEATURE
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.agreement.validity.rules import TimeSeries
    from italian_payroll_engine.compensation.board.price.inputs import BoardTakenEvent

__all__ = ["BOARD_PRICE", "LIVE_IN_TFR", "_handle_board_taken"]

#: Reason of the decision that withholds the price of the board taken.
BOARD_PRICE = "board_price_withheld"
#: Reason of the decision that adds a free live-in board to the TFR base.
LIVE_IN_TFR = "board_value_in_tfr"


def _ccnl_price(ccnl: CCNL | None, kind: str, day: date) -> Decimal:
    rules = None if ccnl is None else ccnl.work_rules
    prices = None if rules is None else rules.board_prices
    series: TimeSeries | None = None if prices is None else getattr(prices, kind)
    period = None if series is None else series.period_at(day)
    value = None if period is None else period.value
    if value is None:
        msg = (
            f"BoardTakenEvent: the CCNL sets no price of a {kind.replace('_', ' ')} on "
            f"{day.isoformat()}: state BoardTakenEvent.{kind}_price"
        )
        raise InvalidInputError(
            msg, field=f"BoardTakenEvent.{kind}_price", feature=FEATURE
        )
    return value


def _decision(
    ctx: _EventHandlerCtx,
    reason: str,
    amount: Decimal,
    inputs: Mapping[str, Decimal | str],
) -> CalculationDecision:
    return CalculationDecision(
        capability=FEATURE,
        status=CalculationStatus.FINAL,
        reason_code=reason,
        rule=f"{ctx.hourly.ruleset}:{FEATURE}",
        rule_version=ctx.hourly.version,
        amount=amount,
        inputs=inputs,
    )


def _handle_live_in(event: BoardTakenEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Value a live-in board and withhold it or add it to the TFR base.

    Returns:
        The issues of the board, and with a stated charge its decision: the
        amount to withhold when the worker pays it, else the TFR delta.
    """
    valued = live_in_value(event, ctx.hourly)
    issues = list(valued.issues)
    if event.live_in_charged is None:
        return EventEffect(issues=issues)
    if event.live_in_charged:
        decision = _decision(ctx, BOARD_PRICE, valued.amount, valued.inputs)
        return EventEffect(decisions=[decision], issues=issues)
    decision = _decision(ctx, LIVE_IN_TFR, valued.amount, valued.inputs)
    return EventEffect(decisions=[decision], issues=issues, tfr_delta=valued.amount)


def _handle_board_taken(event: BoardTakenEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Price the board taken and record the amount to withhold.

    Returns:
        No item and no posting: the ``board_price`` decision with the
        amount, the counts and the unit prices; for a live-in board, what
        :func:`_handle_live_in` returns.
    """
    if event.live_in is not None:
        return _handle_live_in(event, ctx)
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
    decision = _decision(ctx, BOARD_PRICE, money(total), inputs)
    return EventEffect(decisions=[decision])
