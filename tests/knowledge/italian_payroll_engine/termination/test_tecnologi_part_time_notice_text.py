"""Vertical part-time notice: university calendar fact, proportional pay."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def test_unserved_notice_uses_stated_part_time_pay() -> None:
    """2024 university art. 109(9), PDF p. 134; 2008 art. 43 p. 32.

    The university supplies the actual dates of a notice served on a
    vertical or mixed schedule. If dismissed instead without notice,
    two months of full pay at the 2026 B1 first band EUR 2,878.15
    become 24/36 of that, EUR 1,918.77 monthly: EUR 3,837.54.
    The thirteenth notice share is 1,918.77 x 2/12 = EUR 319.80,
    giving EUR 4,157.34 in total. No university-area allowance enters.
    """
    end = date(2026, 3, 31)
    result = commercio_run(
        NoticeIndemnityEvent(end),
        ccnl_id="universita-tecnologi-aran",
        level_code="TECNOLOGO",
        employment_period=EmploymentPeriod(
            date(2026, 2, 25), end, TerminationCause.DISMISSAL, just_cause=False
        ),
        weekly_hours=WeeklyHours(Decimal(24)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")] == [
        Decimal("4157.34")
    ]
