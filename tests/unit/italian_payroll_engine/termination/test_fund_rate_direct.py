"""Pricing a bilateral fund event from its lost wages."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.termination.handlers import _handle_bilateral_fund
from italian_payroll_engine.variable_pay.inputs import BilateralFundEvent

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx


@pytest.mark.parametrize(
    "ccnl",
    [
        None,
        SimpleNamespace(parameters=SimpleNamespace(solidarity_fund=None)),
        SimpleNamespace(
            parameters=SimpleNamespace(
                solidarity_fund=SimpleNamespace(
                    code="MATCH", additional_rate=Decimal("0.04")
                ),
            )
        ),
    ],
)
def test_missing_fund_rate(ccnl: object) -> None:
    """Absent and mismatched funds cannot supply an additional rate."""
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
    assert caught.value.field == "BilateralFundEvent.fund"
    assert caught.value.feature == "bilateral_fund"


def test_matching_lost_wages_are_priced_at_the_additional_rate() -> None:
    """€100 of lost wages at 4% posts €4 employer contribution and no tax."""
    day = date(2026, 3, 10)
    fund = SimpleNamespace(code="MATCH", additional_rate=Decimal("0.04"))
    ccnl = SimpleNamespace(parameters=SimpleNamespace(solidarity_fund=fund))
    ctx = cast(
        "_EventHandlerCtx",
        SimpleNamespace(
            hourly=SimpleNamespace(ccnl=ccnl),
            evt_id="fund",
            cp=CompetencePeriod(year=2026, month=3),
            payment_date=day,
            resolver=load_policy_resolver(),
            context=PolicyContext(year=2026, as_of=day),
            cassa_edile_share=Decimal(0),
        ),
    )
    event = BilateralFundEvent(
        day, Decimal(0), Decimal(0), fund="match_additional", lost_wages=Decimal(100)
    )
    result = _handle_bilateral_fund(event, ctx)
    assert [item.amount for item in result.items] == [Decimal(0), Decimal(4)]
    assert [(intent.account, intent.amount) for intent in result.intents] == [
        (AccountKind.BILATERAL_FUND_EMPLOYEE, Decimal(0)),
        (AccountKind.BILATERAL_FUND_EMPLOYER, Decimal(4)),
    ]
    assert result.irpef_delta == 0
