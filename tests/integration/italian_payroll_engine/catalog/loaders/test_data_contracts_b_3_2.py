"""Bundled CCNL data files load with their expected values.

Covers Metalmeccanica Cooperative, Scuole Privatelaiche Aninsei, Istituzioni
Servizi Socio Assistenziali Anaste, Scuole Maternie Fism, Occhiali Occhialeria
Industria.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl


@pytest.mark.census("metalmeccanica-cooperative")
class TestLoadMetalmeccanicaCooperative:
    """Tests for CCNL Metalmeccanica - Cooperative (C016)."""

    def test_metalmeccanica_cooperative_additional_months(self) -> None:
        """Contract provides 13 additional months (tredicesima only)."""
        ccnl = load_ccnl("metalmeccanica-cooperative")
        assert ccnl.parameters.additional_months.value_at(date(2026, 6, 1)) == Decimal(
            13
        )

    def test_metalmeccanica_cooperative_hourly_divisor(self) -> None:
        """Hourly divisor is 173 (40h/week, metalmeccanici standard)."""
        ccnl = load_ccnl("metalmeccanica-cooperative")
        assert ccnl.parameters.hourly_divisor.value_at(date(2026, 6, 1)) == Decimal(173)

    def test_metalmeccanica_cooperative_seniority_cadence(self) -> None:
        """Seniority increments: biennali (24 months), max 5."""
        ccnl = load_ccnl("metalmeccanica-cooperative")
        si = ccnl.parameters.seniority_increments
        assert si.cadence_months == 24
        assert si.maximum_count == 5


@pytest.mark.census("scuole-private-laiche-aninsei")
class TestLoadScuolePrivatelaicheAninsei:
    """Tests for CCNL Scuole Private Laiche ANINSEI (T231)."""

    def test_scuole_private_laiche_aninsei_level4_salary_2026(self) -> None:
        """Level IV base salary at third tranche (2026-01-01) = 1491.38 EUR."""
        ccnl = load_ccnl("scuole-private-laiche-aninsei")
        lv = next(x for x in ccnl.levels if x.code == "IV")
        assert lv.base_salary.value_at(date(2026, 1, 1)) == Decimal("1491.38")


_YEARS = (2018, 2023, 2025)


@pytest.mark.census("metalmeccanica-cooperative")
def test_metalmeccanica_cooperative_apprenticeship_durations() -> None:
    """Allegato 10 art. 8: 85/90/95% in thirds of 36, 30 or 24 months."""
    tracks = {t.name: t for t in load_ccnl("metalmeccanica-cooperative").apprenticeship}
    for months in (36, 30, 24):
        third = months // 3
        periods = tracks[f"professionalizzante_{months}"].periods
        assert [(p.months_from, getattr(p, "percentage", None)) for p in periods] == [
            (0, Decimal("0.85")),
            (third, Decimal("0.90")),
            (2 * third, Decimal("0.95")),
            (months, Decimal("1.00")),
        ]
