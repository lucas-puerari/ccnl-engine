"""Signed ANAV art. 47 cc. 1-3 (PDF p. 63): the biennium must complete."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.pay_item.facade import SeniorityEarning
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("noleggio-autobus-conducente-anav")


@pytest.mark.parametrize(
    ("last_day", "steps"), [(5, "0.00"), (9, "0.00"), (10, "10.18"), (11, "11.46")]
)
def test_only_a_completed_biennium_can_be_paid_from_the_first(
    last_day: int, steps: str
) -> None:
    """The 10th leaves 21 calendar days. A1's 33.10 pays 8/26 or 9/26."""
    hired = date(2024, 3, 10)
    result = regular_period(
        month=3,
        employment=Employment(
            ccnl_id="noleggio-autobus-conducente-anav",
            level_code="A1",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(hired, date(2026, 3, last_day)),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        ),
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if isinstance(item, SeniorityEarning)
        ),
        Decimal(0),
    ) == Decimal(steps)
