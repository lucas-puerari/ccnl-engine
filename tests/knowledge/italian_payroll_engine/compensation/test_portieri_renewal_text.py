"""Portieri Confedilizia: the 5% tax on the increase of 30 October 2025.

L. 199/2025 art. 1 c. 7: 5% on the increases of 2026 "in attuazione di rinnovi
contrattuali sottoscritti dal 1° gennaio 2024 al 31 dicembre 2026", with up to
33,000 of employment income in 2025; Agenzia delle Entrate, circ. 2/E of 24 February
2026, p. 7: they leave the income.  The table before is that of 24 January 2022
(CNEL, deposit 147902, p. 2), paid up to December 2025: art. 147 c. 4 of the renewal
(PDF p. 85) calls the years from 2023 a "periodo di vacanza contrattuale, durante il
quale ha prodotto i suoi effetti il CCNL scaduto".

By hand, April 2026:

- A3: 1,359.32 less 1,205.04, 154.28, 7.71; C4: 1,512.61 less 1,340.93, 171.68,
  8.58; at half time 85.84, 4.29.
- B4: 1,342.34 less 1,189.98, 152.36 on 173 hours; 181.33 are paid,
  0.880694 x 181.33 = 159.70, and 5% is 7.985: 7.99.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from tests.knowledge.italian_payroll_engine.period.validation_packet.runner import (
    compute_result,
)

pytestmark = [
    pytest.mark.legal_scenario,
    pytest.mark.census("portieri-fabbricati-confedilizia"),
]

_CCNL = "portieri-fabbricati-confedilizia"
_FACTS: dict[str, Any] = {
    "scenario": "ordinary_month",
    "ccnl_id": _CCNL,
    "year": 2026,
    "month": 4,
    "headcount": 1,
    "contract_type": "permanent",
    "hired_on": "2020-01-01",
    "regione": "IT-25",
    "comune_belfiore": "A005",
    "current_year_employment_only_on": "2026-01-01",
    "tfr_treasury_fund": False,
    "pension_fund": "none",
    "seniority_months": 75,
    "seniority_as_of": "2026-04-01",
    "family_composition": "none",
    "employment_sector": "private",
    "opening": "zero_balances_at_january",
}


def _tax(level: str, hours: int, income: str) -> tuple[object, Decimal | None]:
    week = 45 if level == "A3" else 40
    result = compute_result({
        **_FACTS,
        "level_code": level,
        "weekly_hours": hours,
        "full_time_weekly_hours": week,
        "prior_year_employment_income": income,
    })
    decisions = [
        d
        for d in result.decisions
        if d.capability == "rinnovo_substitute_tax"
        and d.inputs.get("paid_in") == "minimum"
    ]
    if not decisions:
        return None, None
    return decisions[0].inputs.get("increment"), decisions[0].amount


@pytest.mark.parametrize(
    ("level", "hours", "increment", "tax"),
    [
        ("A3", 45, "154.28", "7.71"),
        ("C4", 40, "171.68", "8.58"),
        ("C4", 20, "85.84", "4.29"),
        ("B4", 40, "159.70", "7.99"),
    ],
    ids=["porter", "clerk", "half-time", "by-the-hour"],
)
def test_the_increase_is_taxed_at_five_per_cent(
    level: str, hours: int, increment: str, tax: str
) -> None:
    """The scatti are not of the renewal and stay in the income."""
    assert _tax(level, hours, "30000.00") == (Decimal(increment), Decimal(tax))


def test_above_the_income_of_the_law() -> None:
    """With 35,000 in 2025 the whole pay is ordinary income."""
    assert _tax("A3", 45, "35000.00")[1] in {None, Decimal(0)}


def test_every_level_has_its_table_before() -> None:
    """Each rises by 12.80% to the cent or two: the sign of a misread figure."""
    (renewal,) = load_ccnl(_CCNL).parameters.renewals
    for level in load_ccnl(_CCNL).levels:
        before = renewal.minimum_before[level.code]
        after = level.base_salary.periods[0].value
        assert after is not None, level.code
        assert abs(after / before - Decimal("1.128")) < Decimal("0.0001"), level.code
