"""Art. 41, 2014 agreement, PDF p. 37: 160 hours of ferie per year.

160 / 8 = 20 days for a five-day worker. The article does not increase
this entitlement after five years: at level D, October 2026 base pay of
1,674.71 / 174 * 16 hours is 153.99 for the two spurious days.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_ferie_160_hours_at_hire_and_after_five_years() -> None:
    """The signed text promises four weeks, not a 22-day seniority tier."""
    work = load_ccnl("legno-lapidei-artigianato-confartigianato").work_rules
    assert work is not None
    assert work.leave_rules is not None
    for months in (0, 60, 120):
        assert work.leave_rules.annual_days(months, date(2026, 10, 1)) == Decimal(20)
