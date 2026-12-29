"""Regional surtax of 2027 in the regions whose law already sets it.

- Lazio, L.R. 20/2025 art. 2 (GU 3a serie speciale 35/2026): 1.73% up to
  15,000 euro and 3.33% above in 2026-2028; the 1.73% on the whole income up
  to 28,000 euro (c. 2) and the detrazione of 60 euro (c. 3) are of 2026
  alone.  On 27,000 euro: 2026 27,000 x 1.73% = 467.10; 2027 15,000 x 1.73% +
  12,000 x 3.33% = 259.50 + 399.60 = 659.10.  On 29,000 euro: 259.50 + 14,000 x
  3.33% = 725.70, less 60.00 in 2026.
- Emilia-Romagna, L.R. 1/2025 art. 2 (GU 3a s.s. 33/2025): the points added to
  1.23% from 28,000 to 50,000 euro are 1.55 in 2026 and 1.40 from 2027.  On
  40,000 euro: 199.50 + 250.90 + 12,000 x 2.78% = 784.00, or x 2.63% = 766.00.
- Piemonte, L.R. 16/2025 art. 11 (GU 3a s.s. 9/2026): the rates of 2026 run to
  2027.  On 40,000 euro: 243.00 + 348.40 + 12,000 x 3.31% = 988.60.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.surtax.loaders import load_surtax_rules
from italian_payroll_engine.surtax.table.rules import regional_surtax_amount


@pytest.mark.parametrize(
    ("region", "income", "in_2026", "in_2027"),
    [
        ("Lazio", "27000", "467.10", "659.10"),
        ("Lazio", "29000", "665.70", "725.70"),
        ("Emilia-Romagna", "40000", "784.00", "766.00"),
        ("Piemonte", "40000", "988.60", "988.60"),
    ],
)
def test_the_surtax_follows_the_law_of_the_year(
    region: str, income: str, in_2026: str, in_2027: str
) -> None:
    """Each year has the rates and the relief its law gives it."""
    for year, due in ((2026, in_2026), (2027, in_2027)):
        entry = load_surtax_rules(year).regionale[region]
        assert regional_surtax_amount(Decimal(income), entry) == Decimal(due)
