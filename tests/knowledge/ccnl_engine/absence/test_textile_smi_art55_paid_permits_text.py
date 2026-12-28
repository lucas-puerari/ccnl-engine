"""SMI art. 55, signed 2022 PDF pp. 73-74: paid family and donor permits.

At level 3 in March 2026 the EUR 1,853.17 monthly ERN is already paid.
There are 22 working days (176 hours). Three eight-hour days without pay
would cost 1,853.17 x 24 / 176 = EUR 252.71; one eight-hour day would
cost EUR 84.24. Neither deduction applies to the signed paid permits.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import AbsenceEvent
from tests.knowledge.ccnl_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("hours", "unpaid_cost"),
    [(24, "252.71"), (8, "84.24")],
    ids=["bereavement-three-days", "marrow-compatibility-testing-one-day"],
)
def test_art55_paid_permits_keep_the_month_whole(
    hours: int, unpaid_cost: str
) -> None:
    """The signed permit preserves pay; without eligibility these hours cost money."""
    paid = regular_period(ccnl_id="tessile-smi", level_code="3", year=2026, month=3)
    unpaid = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=3,
        events=(
            AbsenceEvent(
                date(2026, 3, 10),
                Decimal(hours),
                no_pay_due=True,
                suspends_accrual=False,
            ),
        ),
    )
    assert paid.period_gross == Decimal("1853.17")
    assert [
        item.amount for item in unpaid.pay_items if item.kind == "absence_deduction"
    ] == [Decimal(unpaid_cost)]
