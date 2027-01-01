"""The extraordinary leave, paid by INPS on the last pay up to a yearly maximum.

Metalmeccanico Federmeccanica C3 impiegato, 2158.26 EUR a month, 13 monthly
payments a year.  By hand (art. 42 c. 5-ter D.Lgs. 151/2001):

- the whole of March 2026, last pay 2158.26: 2158.26 * 13 / 365 =
  76.869534 a day, below the 2026 maximum of 119.14, for 31 days = 2382.96;
  the whole monthly pay 2158.26 is deducted;
- last pay 4000.00: 142.47 a day, capped at 119.14, 31 days = 3693.34;
- a year the bundle does not list is paid uncapped: 4416.44;
- a leap year divides by 366 (INPS circ. 64/2001 par. 4): 4000.00 * 13 /
  366 = 142.076503 a day, for the 29 days of February 2028 = 4120.22.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.absence.insured.extraordinary.handlers import _indemnity
from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates


def test_a_leap_year_divides_by_366() -> None:
    """February 2028: 29 days of 4000.00 * 13 / 366, no 2028 maximum listed."""
    rates = load_insured_absence_rates().extraordinary_leave

    amount, unknown = _indemnity(
        date(2028, 2, 1), date(2028, 2, 29), Decimal(4000) * 13, rates
    )

    assert (amount, unknown) == (Decimal("4120.22"), {2028})
