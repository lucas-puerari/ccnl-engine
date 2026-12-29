"""Bundled CCNL data files load with their expected values.

Covers Sistemazioni Idraulico Forestali Operai, Impianti Sportivi Sport,
Formazione Professionale, Concia Unic.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl


@pytest.mark.census("concia-unic")
class TestLoadConciaUnic:
    """Unit tests for CCNL Industria Conciaria (UNIC) — B101."""

    def test_concia_unic_level_c1_salary_tranche3(self) -> None:
        """Level C1 minimo tabellare at 01/01/2026 is 2234.82 EUR (Allegato n. 1)."""
        ccnl = load_ccnl("concia-unic")
        lv = next(lv for lv in ccnl.levels if lv.code == "C1")
        assert lv.base_salary.value_at(date(2026, 1, 1)) == Decimal("2234.82")

    def test_concia_unic_hourly_divisor(self) -> None:
        """Hourly divisor is 173 (40h/week — Allegato n. 1)."""
        ccnl = load_ccnl("concia-unic")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 1, 1)) == Decimal(173)

    def test_concia_unic_level_a_ind_funzione(self) -> None:
        """Level A has IND_FUNZIONE allowance of 25.82 EUR; B1 has EDR + IPO."""
        ccnl = load_ccnl("concia-unic")
        lv_a = next(lv for lv in ccnl.levels if lv.code == "A")
        codes_a = {fa.code for fa in lv_a.fixed_allowances}
        assert "IND_FUNZIONE" in codes_a
        ind = next(fa for fa in lv_a.fixed_allowances if fa.code == "IND_FUNZIONE")
        assert ind.monthly.value_at(date(2026, 1, 1)) == Decimal("25.82")
        lv_b1 = next(lv for lv in ccnl.levels if lv.code == "B1")
        codes_b1 = {fa.code for fa in lv_b1.fixed_allowances}
        assert codes_b1 == {"EDR", "IPO"}
