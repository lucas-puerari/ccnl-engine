"""Hand oracle: the funds of the Autoscuole UNASCA, June 2026, level 3.

- Fondo EST (Art. 46, pp. 57-58): 15 EUR a month of the employer and 2 of
  the worker, a health fund (1.50 EUR of INPS solidarity); a firm that does
  not pay owes an element of 16 EUR on 14 months.
  The 15 are of the text in force from 1 January 2021 (Art. 50, p. 60); from
  2018 the CCNL of 16 December 2016 had 10.
- Ente bilaterale (p. 7): 2 EUR a month of the employer from September
  2021, on 12 months; a firm that does not pay owes 3 EUR a month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl


@pytest.mark.parametrize(
    ("day", "employer"),
    [
        (date(2018, 1, 1), Decimal("10.00")),
        (date(2020, 12, 31), Decimal("10.00")),
        (date(2021, 1, 1), Decimal("15.00")),
        (date(2026, 12, 31), Decimal("15.00")),
    ],
)
def test_the_fondo_est_share_by_text(day: date, employer: Decimal) -> None:
    """10 euro by the CCNL of 2016, 15 by the text in force from 2021."""
    funds = load_ccnl("autoscuole-unasca").parameters.health_funds
    (est,) = (f for f in funds if f.code == "fondo_est")
    assert est.employer is not None
    assert est.employer.monthly is not None
    assert est.employer.monthly.value_at(day) == employer
