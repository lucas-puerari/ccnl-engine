"""2024 signed renewal and 15 March pay tables, PDF pp. 2, 5, 7, 10.

The 29 February 2024 minimum for artisan wood D is EUR 1,494.71;
55 euros first tranche makes EUR 1,549.71 on 1 March. Artisan stone
5 starts at EUR 1,573.71, then EUR 1,628.71. PMI wood D starts at
EUR 1,505.71, PMI stone 5 at EUR 1,584.71. These are distinct minima.
"""

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


@pytest.mark.parametrize(
    ("level", "sector", "before", "first"),
    [
        ("D", "legno", "1494.71", "1549.71"),
        ("5", "lapidei", "1573.71", "1628.71"),
        ("D", "legno_pmi", "1505.71", "1560.71"),
        ("5", "lapidei_pmi", "1584.71", "1639.71"),
    ],
)
def test_renewal_keeps_the_minimum_before_the_first_tranche(
    level: str, sector: str, before: str, first: str
) -> None:
    """The before figure is the printed prior column, not the current wage."""
    ccnl = load_ccnl("legno-lapidei-artigianato-confartigianato")
    (renewal,) = ccnl.parameters.renewals
    minimum = renewal.stated_minimum_before(level, sector)
    assert minimum == Decimal(before)
    assert Decimal(first) - minimum == Decimal(55)
    assert len(renewal.minimum_before) == 15
    assert len(renewal.minimum_before_by_subsector["legno_pmi"]) == 8
    assert len(renewal.minimum_before_by_subsector["lapidei_pmi"]) == 7
