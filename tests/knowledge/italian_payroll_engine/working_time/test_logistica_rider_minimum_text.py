"""Logistica art. 11 sexies c. 4, the shortest day of a rider (p. 37).

Read on the page image: "L'orario giornaliero, e la conseguente retribuzione,
quale risultante di una o più riprese, non potrà essere inferiore alle 2 ore
complessive".  A rider of 20 hours a week called for one hour on a day off is
paid two: level I, parametro 110, June 2026, (1,718.52 + 10.00) / 168 x 1.18 x 2
= 24.28 (art. 56 c. 16, supplementary hours at 18%).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_a_shorter_day_pays_two_hours() -> None:
    """The caller states two hours for the day: 24.28."""
    owed = OvertimeEvent(
        date(2026, 6, 10),
        Decimal(2),
        kind=OvertimeKind.SUPPLEMENTARY,
        supplementary_hours_before=Decimal(0),
        agreed_annual_hours=Decimal(1040),
    )
    result = commercio_run(
        owed,
        month=6,
        ccnl_id="logistica-trasporto-confetra-viaggiante",
        level_code="I110",
        employment_period=EmploymentPeriod(date(2025, 1, 1), None),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(39)),
    )
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("evt0")]
    assert paid == [Decimal("24.28")]
