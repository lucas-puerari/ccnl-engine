"""SMI art. 84, signed 2022 PDF p. 91: non-lodged discontinuous work.

At level 3 (EUR 1,853.17 in March 2026), a 50-hour week is paid
EUR 1,853.17 x 50/40 = EUR 2,316.46 a month. Ordinary hours 41-50
have no premium; hours 51-55 earn 35%, and hour 56 earns 45%.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _worker(role: bool = True, week: int = 40) -> Employment:
    return Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"discontinuous_no_lodging"}) if role else frozenset(),
        weekly_hours=WeeklyHours(Decimal(week)),
        full_time_weekly_hours=WeeklyHours(Decimal(week)),
        seniority=new_hire(2026),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )


def test_a_fifty_hour_discontinuous_week_is_ordinary_pay() -> None:
    """The signed 50-hour ceiling is not the standard 40-hour week."""
    result = regular_period(employment=_worker(week=50), year=2026, month=3)
    assert result.period_gross == Decimal("2316.46")


@pytest.mark.parametrize(
    ("role", "before", "hours", "expected"),
    [
        pytest.param(True, "40", "10", "107.12", id="ordinary-to-fifty"),
        pytest.param(True, "50", "5", "72.31", id="first-five-after-fifty"),
        pytest.param(True, "55", "1", "15.53", id="later-hour"),
        pytest.param(False, "40", "1", "14.46", id="other-worker"),
    ],
)
def test_a_discontinuous_hour_uses_its_own_week(
    role: bool, before: str, hours: str, expected: str
) -> None:
    """The exceptional ordinary hours do not leak to other workers."""
    worker = _worker(role, week=50 if role and before != "40" else 40)
    result = regular_period(
        employment=worker,
        year=2026,
        month=3,
        events=(
            OvertimeEvent(
                event_date=date(2026, 3, 10),
                hours=Decimal(hours),
                weekly_hours_before=Decimal(before),
            ),
        ),
    )
    assert sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal(expected)
