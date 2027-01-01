"""Direct rejection of duplicate lost-wages contribution amounts."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.inputs import BilateralFundEvent


@pytest.mark.parametrize(
    ("employee", "employer"),
    [(Decimal(1), Decimal(0)), (Decimal(0), Decimal(1))],
)
def test_lost_wages_with_an_amount(employee: Decimal, employer: Decimal) -> None:
    """Neither contribution may be supplied alongside its wage-loss base."""
    with pytest.raises(InvalidInputError) as caught:
        BilateralFundEvent(
            date(2026, 3, 10), employee, employer, lost_wages=Decimal(10)
        )
    assert str(caught.value) == (
        "A lost-wages contribution is computed from its base, not supplied twice"
    )
    assert caught.value.field == "BilateralFundEvent.employer_amount"
    assert caught.value.feature == "bilateral_fund"
