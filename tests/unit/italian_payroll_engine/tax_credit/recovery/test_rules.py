"""open_plan: what a conguaglio puts off of the credits of L. 207/2024.

Art. 1 c. 7 and AdE circ. 4/E/2025 par. 1.2, pp. 17-18: ten equal installments of
what is left after the two credits are set against each other, when above 60 EUR
"anche complessivamente considerato".
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.balance.obligation.models import (
    SOMMA_ESENTE_RECOVERY,
    ULTERIORE_RECOVERY,
)
from italian_payroll_engine.tax_credit.recovery.models import InstallmentRun
from italian_payroll_engine.tax_credit.recovery.rules import open_plan


@pytest.mark.parametrize(
    ("excess", "other", "amount"),
    [
        pytest.param("60.00", "0", None, id="sixty"),
        pytest.param("60.01", "0", "60.01", id="above-sixty"),
        pytest.param("999.98", "951.82", None, id="48.16-left"),
        pytest.param("999.98", "939.98", None, id="sixty-left"),
        pytest.param("999.98", "939.97", "60.01", id="60.01-left"),
        pytest.param("661.19", "747.95", None, id="other-above"),
        pytest.param("40.00", "-20.00", None, id="both-undue-sixty"),
        pytest.param("40.00", "-50.00", "40.00", id="both-undue-ninety"),
        pytest.param("0.50", "-90.00", None, id="too-small-for-ten"),
        pytest.param("1.00", "-90.00", "1.00", id="ten-of-ten-cents"),
    ],
)
def test_the_amount_put_in_installments(
    excess: str, other: str, amount: str | None
) -> None:
    """The excess less the credit still to give."""
    plan = open_plan(ULTERIORE_RECOVERY, Decimal(excess), Decimal(other))

    assert (None if plan is None else plan.original_amount) == (
        None if amount is None else Decimal(amount)
    )


@pytest.mark.parametrize(
    ("limit", "amount", "left"),
    [
        pytest.param("360.00", "400.00", "360.00", id="fits"),
        pytest.param("359.99", "399.98", "359.98", id="a-cent-less"),
        pytest.param("100.00", "111.11", "100.00", id="tax-of-100"),
        pytest.param("100.009", "111.11", "100.00", id="part-of-a-cent"),
        pytest.param("0.89", None, None, id="under-ten-cents-each"),
        pytest.param("0", None, None, id="no-tax"),
        pytest.param("-5.00", None, None, id="below-zero"),
    ],
)
def test_the_limit_of_what_is_put_off(
    limit: str, amount: str | None, left: str | None
) -> None:
    """400 not due: the nine installments after the first fit in the limit."""
    plan = open_plan(ULTERIORE_RECOVERY, Decimal(400), Decimal(0), limit=Decimal(limit))

    if plan is None:
        assert amount is None
        return
    assert plan.original_amount == Decimal(amount or 0)
    assert plan.advance().residual == Decimal(left or 0) <= Decimal(limit)


def test_two_plans_add_up_to_the_two_amounts() -> None:
    """437.81 and 504.10, both undue: the installments make 941.91 to the cent."""
    somma, deduction = Decimal("437.81"), Decimal("504.10")
    total = Decimal(0)
    for plan in (
        open_plan(SOMMA_ESENTE_RECOVERY, somma, -deduction),
        open_plan(ULTERIORE_RECOVERY, deduction, -somma),
    ):
        left = plan
        posted = []
        while left is not None:
            step = left.post(InstallmentRun())
            posted.append(step.amount)
            left = step.remaining
        assert len(posted) == 10
        assert len(set(posted[:9])) == 1
        total += sum(posted)

    assert total == Decimal("941.91")
