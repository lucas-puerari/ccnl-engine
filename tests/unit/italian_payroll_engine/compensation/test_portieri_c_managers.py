"""Profiles C1 and C2 of the Portieri CCNL (signed 2025 renewal).

Tabella C (PDF p. 11) prints the monthly stipendio; art. 30 (PDF p. 32)
adds EUR 155.00 for 13 months to the C1 Quadri, absorbable; art. 127 c. 4
(PDF p. 77) sets the post-2004 scatti at EUR 23.33 (C1) and 20.00 (C2);
art. 62 c. 2 (PDF p. 48) lifts the hours limits, so no overtime band
prices their hours.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

_CCNL = "portieri-fabbricati-confedilizia"


@pytest.mark.census("portieri-fabbricati-confedilizia")
@pytest.mark.parametrize(
    ("code", "values"),
    [
        ("C1", ("2236.10", "2280.82", "2326.44")),
        ("C2", ("2050.57", "2091.58", "2133.41")),
    ],
)
def test_printed_monthly_stipendio(code: str, values: tuple[str, str, str]) -> None:
    """Each year's monthly stipendio matches its Tabella C row."""
    level = load_ccnl(_CCNL).level_by_code(code)
    assert [level.base_salary.value_at(date(y, 3, 1)) for y in range(2026, 2029)] == [
        Decimal(v) for v in values
    ]


@pytest.mark.census("portieri-fabbricati-confedilizia")
@pytest.mark.parametrize(("code", "step"), [("C1", "23.33"), ("C2", "20.00")])
def test_post_2004_seniority_step(code: str, step: str) -> None:
    """Art. 127 c. 4: the post-2004 triennial step of each profile."""
    amounts = load_ccnl(_CCNL).parameters.seniority_increments.amount_by_level
    assert amounts[code].value_at(date(2026, 3, 1)) == Decimal(step)
