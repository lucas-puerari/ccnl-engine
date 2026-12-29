"""Direct rejection of an unsupported lost-wage solidarity fund."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.termination.handlers import _handle_bilateral_fund
from italian_payroll_engine.variable_pay.inputs import BilateralFundEvent

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx


@pytest.mark.parametrize(
    "ccnl", [None, SimpleNamespace(parameters=SimpleNamespace(solidarity_fund=None))]
)
def test_missing_fund_rate(ccnl: object) -> None:
    """Neither an absent CCNL nor an absent fund can supply the rate."""
    ctx = cast("_EventHandlerCtx", SimpleNamespace(hourly=SimpleNamespace(ccnl=ccnl)))
    event = BilateralFundEvent(
        date(2026, 3, 10),
        Decimal(0),
        Decimal(0),
        fund="other_additional",
        lost_wages=Decimal(100),
    )
    with pytest.raises(InvalidInputError) as caught:
        _handle_bilateral_fund(event, ctx)
    assert (
        str(caught.value)
        == "No additional solidarity-fund rate is recorded for these lost wages"
    )
    assert caught.value.field == "BilateralFundEvent.fund"
    assert caught.value.feature == "bilateral_fund"
