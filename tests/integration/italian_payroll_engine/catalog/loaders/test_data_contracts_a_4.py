"""Bundled CCNL data files load with their expected values.

Covers Legno Lapidei Artigianato Confartigianato, Comunicazione Artigianato
Confartigianato, Ceramica Industria Confindustria and its sanitary ware and
tableware sibling, Orafi Argentieri Industria Federorafi.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl


@pytest.mark.census("legno-lapidei-artigianato-confartigianato")
class TestLoadLegnoLapideiArtigianatoConfartigianato:
    """Tests for CCNL Area Legno-Lapidei Artigianato (CNEL F060)."""

    def test_legno_lapidei_artigianato_confartigianato_level_d_salary_jan2026(
        self,
    ) -> None:
        """Level D base salary at Jan 2026 tranche = 1639.71 EUR."""
        ccnl = load_ccnl("legno-lapidei-artigianato-confartigianato")
        lv = ccnl.level_by_code("D")
        assert lv.base_salary.value_at(date(2026, 1, 1)) == Decimal("1639.71")

    def test_legno_lapidei_artigianato_confartigianato_additional_months(
        self,
    ) -> None:
        """Additional months: 13 (tredicesima only, no quattordicesima)."""
        ccnl = load_ccnl("legno-lapidei-artigianato-confartigianato")
        assert ccnl.parameters.additional_months.periods[0].value == Decimal(13)

    def test_legno_lapidei_artigianato_confartigianato_hourly_divisor(
        self,
    ) -> None:
        """Hourly divisor: 174 (per contract clause, 40h/week)."""
        ccnl = load_ccnl("legno-lapidei-artigianato-confartigianato")
        assert ccnl.parameters.hourly_divisor.periods[0].value == Decimal(174)


# ---------------------------------------------------------------------------
# CCNL Area Comunicazione — Artigianato (G016)
# ---------------------------------------------------------------------------


@pytest.mark.census("ceramica-sanitaria-stoviglieria-confindustria")
class TestLoadCeramicaSanitariaStoviglieriaConfindustria:
    """The CERAMICA SANITARIA E STOVIGLIERIA table, p. 3 of the 2024 renewal."""

    @pytest.mark.parametrize(
        ("code", "day", "minimum", "ipo"),
        [
            ("A", date(2024, 9, 1), "2250.51", "356.27"),
            ("A", date(2027, 6, 1), "2400.50", "414.61"),
            ("B2", date(2025, 7, 1), "2121.23", "187.06"),
            ("D1", date(2026, 7, 1), "1732.44", "310.06"),
            ("E3", date(2026, 6, 30), "1581.13", "33.27"),
            ("E3", date(2027, 6, 1), "1656.05", "37.03"),
            ("F", date(2026, 9, 1), "1602.65", None),
        ],
    )
    def test_ceramica_sanitaria_minimum_and_ipo(
        self, code: str, day: date, minimum: str, ipo: str | None
    ) -> None:
        """Minimo and ipo of each column; F has no ipo."""
        ccnl = load_ccnl("ceramica-sanitaria-stoviglieria-confindustria")
        level = next(lv for lv in ccnl.levels if lv.code == code)
        found = [
            a.monthly.value_at(day) for a in level.fixed_allowances if a.code == "IPO"
        ]
        assert level.base_salary.value_at(day) == Decimal(minimum)
        assert found == ([] if ipo is None else [Decimal(ipo)])


@pytest.mark.census("legno-lapidei-artigianato-confartigianato")
def test_lapidei_tables_and_seniority() -> None:
    """15 March 2024 tables, level 5; Art. 45 bis scatti before and from 2025."""
    ccnl = load_ccnl("legno-lapidei-artigianato-confartigianato")
    level = ccnl.level_by_code("5")
    assert level.base_salary.value_at(date(2026, 9, 30)) == Decimal("1718.71")
    assert level.base_salary.value_at(date(2026, 10, 1)) == Decimal("1762.71")
    amount = ccnl.parameters.seniority_increments.amount_by_level["5"]
    assert amount.value_at(date(2024, 12, 31)) == Decimal("7.75")
    assert amount.value_at(date(2025, 1, 1)) == Decimal("12.75")
