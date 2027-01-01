"""The days of diaria a transfer pays to some levels, whatever the event's.

Commercio, Protocollo operatori di vendita art. 10: 10 days of the worker's
diaria without dependants living with them, 20 and one a dependent child
with a family.  The event below asks two days.
"""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from tests.integration.italian_payroll_engine.variable_pay.travel.test_handlers import (
    _run,
)
from tests.unit.italian_payroll_engine.variable_pay.travel.test_daily_share import _trip


def test_an_operatore_is_paid_the_days_of_the_clause() -> None:
    """OV1 with a family and two children: 22 days of a diaria of 60."""
    result = _run(
        _trip(
            relocation=True,
            daily_amount=Decimal(60),
            dependants=1,
            dependent_children=2,
        ),
        ccnl=("commercio-confcommercio", "OV1"),
    )
    (item,) = (i for i in result.pay_items if isinstance(i, TravelAllowanceItem))

    assert (item.quantity, item.amount, item.exempt_amount) == (
        Decimal(22),
        Decimal("1320.00"),
        Decimal("660.00"),
    )
