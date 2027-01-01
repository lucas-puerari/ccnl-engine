"""Hand oracle: the Tessile moda artigianato trasferta, by sector and category.

Art. 85 (stesura 16 July 2024, PDF pp. 112-113, sha256
a42631366ff40865c48517ad61ee7b93002a1a938945946741cff3161d30f310).  Level 4
of the chimica-vetro table from 1 October 2026: 1,818.74 a month, a new hire
with no increment, so pay and minimo agree; over 25 it is 72.7496 a day.

- chimica, a mission over 12 hours: 50%, 36.3748 -> 36.37; after the first
  month 35%, 25.4624 -> 25.46; up to 12 hours: none;
- vetro operai, a mission over 24 hours: 20%, 14.5499 -> 14.55; after the
  first month 15%, 10.9124 -> 10.91; up to 24 hours: none;
- vetro impiegati: 40% up to day 6, 29.0998 -> 29.10; 25% from day 7,
  18.1874 -> 18.19; 20% from day 31 or for habitual travel, 14.55;
- tessile and ceramica: the diaria agreed locally, the caller's amount;
  without it none, with a notice that does not block.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl

_CCNL = "tessile-moda-artigianato-confartigianato"


def test_the_5s_increment_of_16_01_is_of_vetro_only() -> None:
    """Art. 67: '5° S 16,01 solo settore vetro'; chimica 5s takes level 5's."""
    increments = load_ccnl(_CCNL).parameters.seniority_increments_by_subsector

    def amount(subsector: str, level: str) -> object:
        series = increments[subsector].amount_by_level[level]
        return series.value_at(date(2026, 10, 1))

    assert amount("vetro", "5s") == Decimal("16.01")
    assert amount("chimica", "5s") == Decimal("15.49")
    assert amount("vetro", "5") == amount("chimica", "5") == Decimal("15.49")
