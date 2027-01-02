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


@pytest.mark.parametrize(
    ("level", "increment"),
    [
        ("Q1", "33.10"),
        ("Q2", "33.10"),
        ("A1", "33.10"),
        ("A2", "32.19"),
        ("B1", "30.36"),
        ("B2", "29.57"),
        ("B3", "29.39"),
        ("C1", "29.23"),
        ("C2", "27.17"),
        ("C3", "26.61"),
        ("C4", "25.35"),
    ],
)
@pytest.mark.parametrize(
    ("hired", "steps"),
    [(date(2023, 12, 1), 1), (date(2000, 1, 1), 9)],
    ids=["one-biennium", "nine-at-most"],
)
def test_the_increment_of_each_level(
    level: str, increment: str, hired: date, steps: int
) -> None:
    """Art. 47 cc. 1 and 4: the level's amount for each biennium, nine at most."""
    result = regular_period(
        month=3,
        employment=Employment(
            ccnl_id="noleggio-autobus-conducente-anav",
            level_code=level,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(hired),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        ),
    )

    paid = [i.amount for i in result.pay_items if isinstance(i, SeniorityEarning)]
    assert sum(paid, Decimal(0)) == Decimal(increment) * steps
