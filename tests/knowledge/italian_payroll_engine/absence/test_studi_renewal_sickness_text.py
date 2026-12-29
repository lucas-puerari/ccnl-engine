"""Studi renewal arts. 120-121 pp. 14-15: the extra ninety days.

The certified serious illness, days 181-270, reaches the entire wage
from 4 December 2026. Before signing days 241-270 reached only 70%.
For a level 3 worker at 1,770.37 monthly, a 26th is 68.0912:
the change on a single paid day at day 250 is 30% * 68.0912 = 20.43.
The distinct 360-day protection / 300-day paid disability provision
has its own certified episode fact and separate boundary tests.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")


def test_extra_illness_day_before_and_after_signature() -> None:
    """The dated 70% to 100% target; no change to the first 240 days."""
    work_rules = load_ccnl("studi-professionali-confprofessioni").work_rules
    assert work_rules is not None
    rules = work_rules.sickness_rules
    assert rules is not None
    old = rules.in_force(date(2026, 12, 3))
    new = rules.in_force(date(2026, 12, 4))
    assert next(
        b.integration_rate for b in old.serious_day_bands if b.holds(250)
    ) == Decimal("0.7")
    assert next(
        b.integration_rate for b in new.serious_day_bands if b.holds(250)
    ) == Decimal(1)
    assert ((Decimal(1) - Decimal("0.7")) * Decimal("1770.37") / 26).quantize(
        Decimal("0.01")
    ) == Decimal("20.43")
