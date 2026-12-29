"""Signed 2022 CCNL, PDF pp. 208-212 and 219: paid union leave.

The RSU's 55/45 split allocates the *workplace* pool, not the pay rate.
At 100 staff the additional contractual pool is 100 hours: 55/3
individually and 45 distributed to the represented organisations, on top
of the 100 statutory hours. At 180 staff the total is 8 x 12 x 6 = 576
hours: 360 statutory, 216 contractual, 216 x 55% / 6 = 19.8
individual contractual hours. Each worker's allocated paid hours are
counted by the caller among the month's 176 ordinary paid hours. No unpaid
absence is reported for them. An assembly delegate gets one paid day per meeting while
holding the mandate (PDF p. 219).

Level 3 in March 2026 has monthly ERN EUR 1,853.17; its hourly quota is
EUR 1,853.17 / 173 before rounding. Eight paid hours preserve
EUR 85.70 of normal pay, and one paid day preserves EUR 71.28 (1/26).
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("hours", "day", "preserved"),
    [
        ("8", 10, "85.70"),  # An allocated RSU day, 100 staff.
        ("8", 11, "85.70"),  # An allocated RSU day, 180 staff.
        ("8", 12, "71.28"),  # The assembly delegate's paid day, 1/26.
    ],
)
def test_union_hours_preserve_normal_pay(hours: str, day: int, preserved: str) -> None:
    """The paid time is not a bonus on top of the monthly salary."""
    paid = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=3,
        ordinary_hours_worked=ContributableHours(Decimal(176)),
    )
    assert paid.period_gross == Decimal("1853.17")
    unpaid = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=3,
        events=(
            AbsenceEvent(
                date(2026, 3, day),
                Decimal(hours),
                hourly_rate=Decimal(preserved) / Decimal(hours),
                no_pay_due=False,
            ),
        ),
    )
    assert [
        item.amount for item in unpaid.pay_items if item.kind == "absence_deduction"
    ] == [Decimal(preserved)]
    assert not any(item.kind == "absence_deduction" for item in paid.pay_items)
    assert not any(blocker.feature == "absence" for blocker in paid.blockers)
