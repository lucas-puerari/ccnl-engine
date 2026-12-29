"""Renewal annex art. 6(1)(b), signed PDF p. 14, CNEL 173022.

For a qualifying fund suspension, the employer owes 1.5% of the wages
lost by the worker. EUR 1,000 in lost wages entails EUR 15 employer
contribution and EUR 0 employee contribution; no suspension owes none.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import BilateralFundEvent
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_qualifying_suspension_contribution_uses_lost_wages_not_salary() -> None:
    """The caller certifies the qualifying fund benefit and EUR 1,000 loss."""
    result = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        BilateralFundEvent(
            date(2026, 3, 10),
            Decimal(0),
            Decimal(0),
            fund="fondo_solidarieta_credito_additional",
            lost_wages=Decimal(1000),
        ),
    )
    assert [item.amount for item in result.pay_items if "_evt0_er" in item.item_id] == [
        Decimal("15.00")
    ]
    assert [
        item.amount for item in result.pay_items if "_evt0_emp" in item.item_id
    ] == [Decimal(0)]
