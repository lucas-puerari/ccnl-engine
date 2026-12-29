"""Logistica art. 11 quinquies c. 7, the drivers of level G (p. 36).

Read on the page image: the company agreement sets, outside the municipality,
an allowance "ai sensi di quanto disposto dall'art. 51 c.5 del TUIR il cui
valore non potrà essere inferiore a 13 €"; inside it alone, "un buono pasto del
valore minimo di 8 €".  Five days are 65.00 and 40.00 at the minimum, both free
of tax and contributions: 13.00 is below the 46.48 a day of the TUIR.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent, WelfareEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("logistica-trasporto-confetra-viaggiante")

_DAY = date(2026, 6, 10)


def _run(*events: TravelAllowanceEvent | WelfareEvent) -> PeriodResult:
    return commercio_run(
        *events,
        month=6,
        ccnl_id="logistica-trasporto-confetra-viaggiante",
        level_code="G1",
        employment_period=EmploymentPeriod(date(2025, 1, 1), None),
    )


def _check(event: TravelAllowanceEvent | WelfareEvent, paid: str) -> None:
    """Check the amount of the event, and that no base moves with it."""
    result, plain = _run(event), _run()
    items = [i.amount for i in result.pay_items if i.item_id.endswith("evt0")]
    assert items == [Decimal(paid)]
    for item in ("inps_employee", "irpef", "tfr"):
        assert amounts(result, item) == amounts(plain, item)


def test_the_allowance_outside_the_municipality() -> None:
    """Five days at the minimum of 13: 65.00."""
    allowance = TravelAllowanceEvent(
        _DAY,
        days=5,
        outside_municipality=True,
        meals_lodging="none",
        daily_amount=Decimal(13),
    )
    _check(allowance, "65.00")


def test_the_voucher_inside_the_municipality() -> None:
    """Five vouchers at the minimum of 8: 40.00."""
    _check(WelfareEvent(_DAY, Decimal(40)), "40.00")
