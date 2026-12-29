"""FIPE ANGEM signed CCNL 32a2831b6ff1, art. 185, pp. 128-129.

"Previdenza complementare" identifies Fonte; "0,55% (di cui lo 0,05%
costituisce la quota associativa) ... della retribuzione utile per il
computo del TFR a carico del lavoratore" and the same "a carico del
datore di lavoro" (scan, OCR corrected). Thus both rates are 0.55 / 100
= 0.0055 of the TFR base.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.fund.models import EmployerFund


def _fonte() -> EmployerFund:
    return next(
        f
        for f in load_ccnl("pubblici-esercizi-fipe-angem").parameters.employer_funds
        if f.code == "FONTE"
    )


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_fonte_uses_tfr_base_for_complementary_pension() -> None:
    """Fonte is the complementary pension fund on TFR-eligible wages."""
    assert _fonte().contribution_base.value == "tfr_base"


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_fonte_collects_055_percent_from_each_side() -> None:
    """Fonte takes at least 0.55% of TFR base from each side."""
    fund = _fonte()
    if fund.employee_min_rate is None:
        pytest.fail("missing employee Fonte rate")
    assert fund.rate.value_at(date(2026, 1, 1)) == Decimal(".0055")
    assert fund.employee_min_rate.value_at(date(2026, 1, 1)) == Decimal(".0055")
