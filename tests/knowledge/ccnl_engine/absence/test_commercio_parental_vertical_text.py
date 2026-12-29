"""INPS circular 130/2026, paragraph 6, on a three-day vertical week.

Commercio level 4, 24/40 weekly hours, June 2026: 14 scheduled weekdays
and 8 weekend rest days = 22 indemnified days, not 30. At 80% of a
1,276.10 monthly statutory base (monthly pay 1,093.80 plus 2/12 extra
months) the hand calculation is 1,276.10 / 30 * .8 * 22 = 748.65 EUR,
instead of 1,020.88 EUR for 30 calendar days. With the separately stated
base 1,247.175, the same count gives 731.68 instead of 997.74 EUR.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import ParentalLeaveEvent, ParentalLeaveTaken
from ccnl_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)
from tests.knowledge.ccnl_engine.turismo_cases import run


@pytest.mark.census("commercio-confcommercio")
def test_june_vertical_leave_pays_only_work_and_rest_not_contractual_pauses() -> None:
    """The statutory indemnity is twenty-two thirtieths of the monthly 80%."""
    result = run(
        "regular",
        6,
        hired=date(2020, 1, 1),
        ccnl="commercio-confcommercio",
        period=EmploymentPeriod(date(2020, 1, 1)),
        events=(
            ParentalLeaveEvent(
                date(2026, 6, 1),
                date(2026, 6, 30),
                date(2025, 6, 1),
                ParentalLeaveTaken(0, 0, 0),
                date(2025, 9, 1),
            ),
        ),
        employment={
            "level_code": "4",
            "contract_type": Permanent(),
            "category": WorkerCategory.IMPIEGATO,
            "weekly_hours": WeeklyHours(Decimal(24)),
            "full_time_weekly_hours": WeeklyHours(Decimal(40)),
            "full_time_week_days": 5,
            "work_pattern": WorkPattern((Decimal(8),) * 3 + (Decimal(0),) * 4),
        },
    )
    items = {
        i.item_id.rsplit("_evt0_", 1)[1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }
    assert items["inps"] == Decimal("748.65")
