"""Signed ABI art. 53(4), PDF p. 133 and annex 3, PDF p. 298."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize("level", ["1e2A", "3A1", "QD3"])
def test_regular_underground_duty_pays_annex_three(level: str) -> None:
    """Art. 53(4): predominantly underground duty earns EUR 45.99 monthly.

    At 3A1 in March 2026: 2742.34 + two 24.77 steps + 45.99 = 2837.87.
    The employer states continuous, predominant assignment as a role.
    """
    normal = commercio_run(ccnl_id="bancari-abi", level_code=level)
    underground = commercio_run(
        ccnl_id="bancari-abi", level_code=level, roles=frozenset({"sottosuolo"})
    )
    assert underground.period_gross - normal.period_gross == Decimal("45.99")
    if level == "3A1":
        assert underground.period_gross == Decimal("2837.87")


def test_underground_allowance_does_not_add_a_thirteenth_installment() -> None:
    """Art. 51(1), p. 129 and Annex 3 p. 298: 12 x 45.99 = 551.88.

    Annex 3 does not provide a thirteenth instalment, so extra-month pay
    differs by EUR 0, not EUR 45.99, for the underground assignment.
    """
    run = PayrollRun.thirteenth(2026, 12)
    ordinary = commercio_run(ccnl_id="bancari-abi", level_code="3A1", run=run, month=12)
    underground = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        run=run,
        month=12,
        roles=frozenset({"sottosuolo"}),
    )
    assert underground.period_gross - ordinary.period_gross == Decimal(0)
