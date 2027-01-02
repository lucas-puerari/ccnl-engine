"""University overtime before the December 2025 replacement table."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.working_time.overtime.policies import (
    CCNLOvertimeBands,
    resolve_overtime_rate,
)

pytestmark = pytest.mark.census("universita-aran")


def test_daytime_collaboratore_overtime_before_the_flat_table() -> None:
    """2008 art. 86(3) PDF p. 61; 2022-24 B1 p. 53; 2025-27 B1 p. 21.

    C4 €22,831.08 / 12 plus €117.12 from January 2024, then another
    €43.41 from January 2025. Multiply those monthly bases by 13/12 for
    thirteenth, divide by 156 and multiply by 1.15: €16.13 and €16.48.
    Starting 24 December the signed B4 PDF p. 55 sets €16.13 again.
    """
    agreement = load_ccnl("universita-aran")
    for day, expected in (
        (date(2024, 12, 31), "16.13"),
        (date(2025, 1, 1), "16.48"),
        (date(2025, 12, 23), "16.48"),
        (date(2025, 12, 24), "16.13"),
    ):
        bands = CCNLOvertimeBands.of(agreement, day.year, "COLLABORATORE")
        priced = resolve_overtime_rate(OvertimeEvent(day, Decimal(1)), bands)
        assert priced.hourly_amount == Decimal(expected)
