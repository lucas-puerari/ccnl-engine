"""Gomma plastica art. 12 c. 4: weekday daytime overtime by the weekly hour.

Signed text of 16 September 2020, PDF pp. 37-39: "dalla 41a alla 48a ora
settimanale 18%, per la 49a ora 25%, per le ore successive 35%", on the hourly
share of the elements of art. 19 c. 1 (minimum and seniority steps), over 173.
Level F in March 2026: 2,021.12 + 3 x 13.94 = 2,062.94.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


@pytest.mark.parametrize(
    ("before", "hours", "paid"),
    [(40, 8, "112.57"), (48, 3, "47.10")],
    ids=["41-48", "49-on"],
)
def test_the_tiers_of_the_week(before: int, hours: int, paid: str) -> None:
    """2,062.94 / 173 x 8 x 1.18 = 112.57; x (1.25 + 2 x 1.35) = 47.10."""
    event = OvertimeEvent(
        date(2026, 3, 12), Decimal(hours), weekly_hours_before=Decimal(before)
    )
    result = commercio_run(
        event,
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="F",
        category=WorkerCategory.OPERAIO,
    )

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(paid)]
