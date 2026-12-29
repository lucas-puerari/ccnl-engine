"""The increments past an old maximum start when the maximum was raised.

Portieri art. 125: eight three-yearly increments up to 2003, twelve from 1 January
2004; EUR 1.03 when matured up to 31 December 1973 (c. 3 a), 7.75 later, 10.00 from
2004.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.portieri_cases import item, month


@pytest.mark.parametrize(
    ("hired", "paid"),
    [
        (date(1979, 11, 1), "102.00"),
        (date(1980, 2, 1), "104.25"),
        (date(1971, 1, 1), "102.00"),
        (date(1970, 12, 1), "95.28"),
    ],
    ids=["eight-by-2003", "seven-by-2003", "first-in-1974", "first-in-1973"],
)
def test_the_twelve_increments(hired: date, paid: str) -> None:
    """8 x 7.75 + 4 x 10; 7 x 7.75 + 5 x 10; one of the eight at 1.03."""
    result = month("A3", 3, employment_period=EmploymentPeriod(hired))

    assert item(result, "seniority") == Decimal(paid)
