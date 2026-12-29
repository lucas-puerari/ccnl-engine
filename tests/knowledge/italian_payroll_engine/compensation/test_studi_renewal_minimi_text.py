"""Studi renewal, art. 140 p. 16: level 3 on 1 December 2026 is 1,726.37.

The printed additions are 70.35 on 1 March 2027, 30.15 on 1 November
2027, 70.35 on 1 March 2028 and 30.15 on 1 November 2028. The resulting
minima are arithmetic, not printed: 1,796.72, 1,826.87, 1,897.22,
1,927.37. The tax tables for 2028 are not in the bundle, so this test reads
the dated minimum used by payroll rather than making an unsupported 2028 run.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")


@pytest.mark.parametrize(
    ("day", "minimum"),
    [
        (date(2027, 2, 28), "1726.37"),
        (date(2027, 3, 1), "1796.72"),
        (date(2027, 10, 31), "1796.72"),
        (date(2027, 11, 1), "1826.87"),
        (date(2028, 2, 29), "1826.87"),
        (date(2028, 3, 1), "1897.22"),
        (date(2028, 10, 31), "1897.22"),
        (date(2028, 11, 1), "1927.37"),
    ],
)
def test_tabular_increase_before_and_after_each_tranche(
    day: date, minimum: str
) -> None:
    """The art. 140 additions by hand, without unknown future IPCA changes."""
    series = (
        load_ccnl("studi-professionali-confprofessioni").level_by_code("3").base_salary
    )
    assert series.value_at(day) == Decimal(minimum)
