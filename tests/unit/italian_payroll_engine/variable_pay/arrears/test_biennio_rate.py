"""The rate of the separate taxation of arrears from the income of the biennio.

Art. 21 TUIR (Normattiva, text in force from 31-12-2024 to 31-12-2026,
page sha256 9638f2c5aec6e3615193a672b6d07c3cd31083640b1c890b73022aa9951745f1):
c. 1, "l'aliquota corrispondente alla metà del reddito complessivo netto del
contribuente nel biennio anteriore all'anno in cui [...] sono percepiti"
for the arrears of art. 17 c. 1 lett. b; c. 3, a year without income takes
half the other's, two years without income the rate of the first bracket.

Arrears of June 2025 paid in March 2026, EUR 2,000.00.  Income 30,000 and
32,000: half 31,000, IRPEF 2026 28,000 x 23% + 3,000 x 33% = 7,430, rate
7,430 / 31,000; the taxable is 2,000 less 189.80 of employee INPS (9.49%),
tax 1,810.20 x rate = 433.86.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import PriorYearTaxFacts
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent

_ARREARS = ArrearsEvent(
    date(2026, 3, 28), Decimal("2000.00"), reference_period=PeriodId(2025, 6)
)


def test_negative_unused_deductions_are_rejected() -> None:
    """An amount of deductions is not negative."""
    with pytest.raises(InvalidInputError, match="unused_deductions"):
        replace(_ARREARS, unused_deductions=Decimal(-1))


@pytest.mark.parametrize("biennio", [(Decimal(1),), (Decimal(-1), Decimal(1))])
def test_the_biennio_is_two_non_negative_amounts(
    biennio: tuple[Decimal, ...],
) -> None:
    """One amount, or a negative one, is rejected."""
    with pytest.raises(InvalidInputError, match="net_income_biennio"):
        PriorYearTaxFacts(net_income_biennio=biennio)  # type: ignore[arg-type]
