"""ABI art. 38(12-13), signed coordinated PDF p. 97.

The part-time cash-desk allowance follows the contracted hours. The
separate daily minimum of two fifths on a short assignment is not tested.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


def test_half_time_cash_desk_receives_half_the_full_time_risk_allowance() -> None:
    """Annex 5 p. 300: busy desk a EUR 126.62/month; half is EUR 63.31."""
    without = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        weekly_hours=WeeklyHours(Decimal("18.5")),
        full_time_weekly_hours=WeeklyHours(Decimal(37)),
    )
    with_desk = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        roles=frozenset({"cash_a_busy"}),
        weekly_hours=WeeklyHours(Decimal("18.5")),
        full_time_weekly_hours=WeeklyHours(Decimal(37)),
    )
    assert with_desk.period_gross - without.period_gross == Decimal("63.31")
