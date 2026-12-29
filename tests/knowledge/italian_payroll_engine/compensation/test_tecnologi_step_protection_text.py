"""Sequence art. 7(2): future salary positions absorb the personal allowance."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("universita-tecnologi-aran")


@pytest.mark.parametrize(
    ("year", "month", "expected"),
    [(2026, 2, "60.00"), (2026, 3, "171.85"), (2027, 1, "0")],
)
def test_protection_absorbed_by_next_step(year: int, month: int, expected: str) -> None:
    """Sequence art. 7(2), PDF p. 7; table A p. 9; 2026 B1 p. 21.

    Previous monthly salary exceeds the EUR 2,750 first band by EUR 300.
    In February six thirtieths pay EUR 60. In March the EUR 128.15
    base rise leaves EUR 171.85. Six years completed on 1 March 2026
    first give a step on 1 January 2027: EUR 367.35 exceeds the
    balance, which is zero, not negative.
    """
    result = regular_period(
        year=year,
        month=month,
        employment=Employment(
            ccnl_id="universita-tecnologi-aran",
            level_code="TECNOLOGO",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2026, 2, 25)),
            seniority=SeniorityFact.since(
                date(2020, 3, 1), SenioritySource.EMPLOYER_RECORDS
            ),
            pension_fund=NoPensionFund(),
            individual_elements=(
                IndividualElement(
                    "personal_protection",
                    Decimal(300),
                    absorbable=True,
                    as_of=date(2026, 2, 25),
                ),
            ),
        ),
    )
    assert sum(
        (i.amount for i in result.pay_items if i.kind == "fixed_allowance_earning"),
        Decimal(0),
    ) == Decimal(expected)
