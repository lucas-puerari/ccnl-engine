"""ABI art. 113(8), signed coordinated PDF p. 268: multiperiod exit."""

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


def test_multiperiod_exit_excess_at_plain_hourly_rate() -> None:
    """Art. 113(8): the timesheet reports eight unbalanced hours at exit.

    Art. 114(15), p. 271: 3A1 EUR 2742.34 * 13/360/7.4 * 8 = EUR 107.06,
    with no 25% overtime premium. On exit, three 2026 thirteenth ratei
    also mature: 2742.34 * 3/12 = 685.59; gross is therefore 3534.99.
    Ordinary months never pass the excess event.
    """
    result = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        OvertimeEvent(
            date(2026, 3, 31),
            Decimal(8),
            multiplier=Decimal(1),
            kind=OvertimeKind.MULTIWEEK,
        ),
        ended=date(2026, 3, 31),
    )
    assert result.period_gross == Decimal("3534.99")
    assert any(i.amount == Decimal("107.06") for i in result.pay_items)
