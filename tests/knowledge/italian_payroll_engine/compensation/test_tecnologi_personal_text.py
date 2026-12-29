"""Sequence art. 7: caller-stated reserved-competition pay protection."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, IndividualElement
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def test_reserved_competition_personal_difference_against_march_increase() -> None:
    """Sequence art. 7 pp. 6-7, table A p. 9; 2026 B1 p. 21.

    Previous pay is a caller fact: if it was EUR 3,050, its difference from
    the table A first band of EUR 2,750 is EUR 300 on 25 February.
    March B1 increases the table base by EUR 128.15 to EUR 2,878.15.
    The remaining allowance is EUR 171.85, total still EUR 3,050.
    """
    result = commercio_run(
        ccnl_id="universita-tecnologi-aran",
        level_code="TECNOLOGO",
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        individual_elements=(
            IndividualElement(
                "reserved_competition_personal",
                Decimal(300),
                absorbable=True,
                as_of=date(2026, 2, 25),
            ),
        ),
    )
    base = sum(
        (i.amount for i in result.pay_items if i.kind == "base_salary_earning"),
        Decimal(0),
    )
    preserved = sum(
        (
            i.amount
            for i in result.pay_items
            if i.item_id.startswith("individual_")
            or i.kind == "fixed_allowance_earning"
        ),
        Decimal(0),
    )
    assert base == Decimal("2878.15")
    assert preserved == Decimal("171.85")
    assert base + preserved == Decimal(3050)
