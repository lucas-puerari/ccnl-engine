"""General Art. 27 of the food industry agreement, not the special sections."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, HigherDuties, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("alimentari-federalimentare")


@pytest.mark.parametrize(
    ("start", "replacement", "expected"),
    [
        (date(2026, 3, 1), False, "57.11"),
        (date(2026, 2, 9), True, "57.11"),
        (date(2026, 3, 1), True, "18.17"),
        (date(2026, 3, 12), True, "0.00"),
    ],
    ids=[
        "day_one",
        "replacement_after_twenty",
        "replacement_split",
        "replacement_wait",
    ],
)
def test_general_food_duty_difference(
    start: date, replacement: bool, expected: str
) -> None:
    """Higher TEM 1,853.19 less actual 1,796.08 including 65.70 IAR is 57.11.

    In a 31-day March, the level difference begins on day 21 for replacement.
    """
    result = commercio_run(
        ccnl_id="alimentari-federalimentare",
        level_code="6",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
        higher_duties=(HigherDuties("5", start, None, replacement),),
    )
    premium = sum(
        (i.amount for i in result.pay_items if "HIGHER_DUTIES" in i.item_id), Decimal(0)
    )
    assert premium == Decimal(expected)
    assert not any(i.code == "higher_duties_passage_reached" for i in result.issues)


def test_general_food_passage_after_one_and_a_half_months() -> None:
    """Thirty-one days in January and fifteen in February complete the term."""
    result = commercio_run(
        ccnl_id="alimentari-federalimentare",
        level_code="6",
        month=2,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
        higher_duties=(HigherDuties("5", date(2026, 1, 1), None, False),),
    )
    (issue,) = [i for i in result.issues if i.code == "higher_duties_passage_reached"]
    assert "2026-02-15" in issue.message


@pytest.mark.parametrize(
    ("role", "start", "amount"),
    [
        ("sugar_industry", 1, "60.20"),
        ("oil_industry", 1, "18.17"),
        ("oil_industry", 12, "0.00"),
    ],
    ids=["sugar-from-day-one", "oil-from-day-21", "oil-wait"],
)
def test_section_replacement_pay(role: str, start: int, amount: str) -> None:
    """The sugar fixed production gap is EUR 33.90 minus EUR 30.81."""
    result = commercio_run(
        ccnl_id="alimentari-federalimentare",
        level_code="6",
        roles=frozenset({role}),
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        higher_duties=(HigherDuties("5", date(2026, 3, start), None, True),),
    )
    assert sum(
        i.amount for i in result.pay_items if "HIGHER_DUTIES" in i.item_id
    ) == Decimal(amount)
    assert not any(i.code == "higher_duties_passage_reached" for i in result.issues)
