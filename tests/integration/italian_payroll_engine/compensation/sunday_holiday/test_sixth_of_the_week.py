"""A holiday of a worker paid by the hour: a sixth of the week.

Portieri art. 79 c. 4: "1/26 della retribuzione mensile ovvero 1/6 di quella
settimanale".  B4 with two scatti, (1,342.34 + 27.68) x 6.6667 / 173 = 52.79; a D1,
paid by the month, 1,459.90 / 26 = 56.15.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.portieri_cases import item, month


@pytest.mark.parametrize(("level", "paid"), [("B4", "52.79"), ("D1", "56.15")])
def test_a_holiday_on_the_weekly_rest(level: str, paid: str) -> None:
    """1 November 2026 is a Sunday."""
    assert item(month(level, 11), "sunday_holiday") == Decimal(paid)


@pytest.mark.parametrize(("level", "paid"), [("B4", "52.79"), ("D1", "56.15")])
def test_a_former_festivity(level: str, paid: str) -> None:
    """19 March, one day more."""
    assert item(month(level, 3), "further_holiday") == Decimal(paid)
