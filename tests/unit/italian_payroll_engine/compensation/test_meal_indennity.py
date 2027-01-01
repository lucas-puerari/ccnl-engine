"""The meal owed to a domestic worker and not given, paid in cash.

CCNL lavoro domestico of 28 October 2025 (Assindatcolf PDF, sha256
122ca6a72196a835976abac7fb988dc1502973941d52891a546512347fdc9dcf), Art. 14
c. 8, p. 26: on 6 or more hours a day with continuous presence the worker is
owed the meal "ovvero, in difetto di erogazione, un'indennità pari al suo
valore convenzionale"; Tabella F 2026, p. 59: pranzo e/o colazione 2.33.
Twelve days: 2.33 x 12 = 27.96.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine import (
    InvalidInputError,
)
from italian_payroll_engine.events import MealIndennityEvent


@pytest.mark.parametrize("days", [0, 32])
def test_the_days_fall_in_the_month(days: int) -> None:
    """From 1 to the days of the month."""
    with pytest.raises(InvalidInputError, match=r"MealIndennityEvent\.days"):
        MealIndennityEvent(date(2026, 3, 9), days)


def test_february_has_28_days() -> None:
    """29 days do not fit February 2026."""
    with pytest.raises(
        InvalidInputError,
        match=r"^MealIndennityEvent\.days must be at most 28, the days of its month$",
    ) as error:
        MealIndennityEvent(date(2026, 2, 9), 29)
    assert error.value.feature == "meal_indennity"
