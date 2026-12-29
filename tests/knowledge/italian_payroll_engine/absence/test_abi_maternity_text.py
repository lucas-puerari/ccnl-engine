"""Signed ABI art. 67 cc. 1-2, coordinated PDF p. 176: maternity pays in full."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import MaternityLeaveEvent
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_full_month_of_maternity_keeps_the_ordinary_wage() -> None:
    """3A1 March: INPS (2742.34 x 13/12 / 30) x 80% x 31 = 2455.92.

    The employer pays the difference, EUR 286.42, to reach EUR 2742.34.
    Art. 67 also covers early interdiction and does not cap top-up at five months.
    """
    result = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        MaternityLeaveEvent(date(2026, 1, 1), date(2026, 7, 31)),
    )
    inps = sum(
        (item.amount for item in result.pay_items if item.item_id.endswith("_inps")),
        Decimal(0),
    )
    top_up = sum(
        (item.amount for item in result.pay_items if item.item_id.endswith("_intg")),
        Decimal(0),
    )
    assert inps == Decimal("2455.92")
    assert top_up == Decimal("286.42")
    assert inps + top_up == Decimal("2742.34")
