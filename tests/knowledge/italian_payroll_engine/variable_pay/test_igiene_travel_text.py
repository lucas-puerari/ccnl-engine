"""Servizi ambientali, art. 33 cc. 4-5, pp. 108-109: the daily allowance.

C. 4 letter b: a trip above 12 hours and up to 24 pays "un'indennità giornaliera
pari al 50% della retribuzione individuale"; up to 12 hours only the meals are
refunded.  C. 5: each further cycle of 24 hours pays another one when it lasts
more than 12 hours.

The retribuzione individuale (art. 27 c. 3, p. 91) is the base, the steps, merit
and ad personam, without the EDR and the integrative allowance.  C1 hired in
2014: 2,148.77 + 69.73 = 2,218.50; half of 1/26 is 42.66.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.igiene_cases import payslip

pytestmark = pytest.mark.census("igiene-ambientale-utilitalia")


@pytest.mark.parametrize(
    ("cycles", "amount"),
    [
        ((12,), "0"),
        ((13,), "42.66"),
        ((24,), "42.66"),
        ((24, 12), "42.66"),
        ((24, 13), "85.32"),
    ],
    ids=["twelve", "above_twelve", "whole_day", "short_second", "long_second"],
)
def test_half_a_day_for_each_cycle(cycles: tuple[int, ...], amount: str) -> None:
    """Art. 33 cc. 4-5: 42.66 for each cycle above twelve hours."""
    trips = (
        TravelAllowanceEvent(
            event_date=date(2026, 9, 8),
            days=1,
            outside_municipality=True,
            meals_lodging="both",
            hours_away=Decimal(hours),
        )
        for hours in cycles
    )
    paid, plain = payslip(9, None, *trips), payslip(9)
    assert paid.period_gross - plain.period_gross == Decimal(amount)
