"""FIPE ANGEM pay tables, PDFs 0e6cb39be926 and 32a2831b6ff1.

Collective catering agreement p. 2: level 4 June 2026 base 1167.75 EUR
plus contingency 524.94 EUR = 1692.69 EUR minimum (scan, OCR corrected).
Art. 163, p. 119: level 4 contingenza is 524.94 EUR
(scan, OCR corrected). Art. 182, p. 127: level 4 seniority step is
33.05 EUR; a step matures every four years = 48 months
(scan, OCR corrected).
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

_C = load_ccnl("pubblici-esercizi-fipe-angem")


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_level_four_minimum_is_1692_69_in_june_2026() -> None:
    """Level 4 minimum from June 2026 is 1692.69 EUR monthly."""
    level = next(level for level in _C.levels if level.code == "4")
    assert level.base_salary.value_at(date(2026, 6, 1)) == Decimal("1692.69")


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_minimum_includes_524_94_contingency() -> None:
    """The level 4 minimum includes 524.94 EUR contingency and 1167.75 base."""
    level = next(level for level in _C.levels if level.code == "4")
    assert level.base_salary.value_at(date(2026, 6, 1)) == Decimal("524.94") + Decimal(
        "1167.75"
    )


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_level_four_seniority_adds_33_05_each_four_years() -> None:
    """Level 4 earns a 33.05 EUR seniority step every 48 months."""
    increments = _C.parameters.seniority_increments
    if increments is None:
        pytest.fail("missing seniority increments")
    assert increments.cadence_months == 48
    assert increments.amount_by_level["4"].value_at(date(2026, 1, 1)) == Decimal(
        "33.05"
    )
