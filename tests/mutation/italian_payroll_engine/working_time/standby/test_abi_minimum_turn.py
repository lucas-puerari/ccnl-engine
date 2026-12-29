"""The minimum of an ABI short availability turn must not be prorated away."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.working_time.standby.inputs import StandbyEvent, StandbyKind
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)


def test_minimum_applies_only_when_prorated_turn_is_below_it() -> None:
    """Art. 44(2): 10 hours yield 12.78, floor 13.95; 12 yield 15.34."""
    ordinary = _run("3A1", PayrollRun.regular(2026, 3)).period_gross

    def pay(hours: int) -> Decimal:
        result = _run(
            "3A1",
            PayrollRun.regular(2026, 3),
            StandbyEvent(date(2026, 3, 10), StandbyKind.HOURS, Decimal(hours)),
        )
        return result.period_gross - ordinary

    assert pay(10) == Decimal("13.95")
    assert pay(12) == Decimal("15.34")
