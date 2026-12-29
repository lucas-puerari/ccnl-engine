"""ABI art. 113(3), signed PDF p. 267: pay the contractual week in either phase."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_a_long_programme_week_keeps_the_contractual_salary() -> None:
    """Art. 113(3), p. 267: eight programmed hours add EUR 0 to EUR 2742.34.

    This is a programme week, not eight unscheduled overtime hours.
    """
    result = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        OvertimeEvent(date(2026, 3, 10), Decimal(8), None, kind=OvertimeKind.MULTIWEEK),
    )
    assert result.period_gross == Decimal("2742.34")
    assert any(item.amount == Decimal("0.00") for item in result.pay_items)
