"""Signed base Art. 24 cc. 5-6 (p. 52), Annex 1 (p. 99), Arts. 19 and 57.

Where no company result premium applies, the monthly substitute is EUR 30
at level I, EUR 37 at F and EUR 51 at Q. At I it amounts to EUR 390 for
13 months (12 regular payments plus its Christmas share), before tax.
The 2025 renewal (p. 32) keeps the substitute unless bargaining replaces it.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_annex_one_all_ten_monthly_amounts() -> None:
    """Annex 1, PDF p. 99: the contract, not the engine, sets these amounts."""
    ccnl = load_ccnl("gomma-plastica-federazione-gomma-plastica")
    expected = dict(
        zip(
            "IHGFEDCBAQ",
            map(Decimal, [30, 33, 35, 37, 39, 42, 43, 44, 47, 51]),
            strict=True,
        )
    )
    for code, amount in expected.items():
        allowance = next(
            a
            for a in ccnl.level_by_code(code).fixed_allowances
            if a.code == "GP_PDR_SOSTITUTIVO"
        )
        # Art. 24 c. 6 starts on 1 January 2022 (base text, p. 99).
        assert allowance.monthly.periods[0].valid_from == date(2022, 1, 1)
        assert allowance.monthly.value_at(date(2022, 1, 1)) == amount
        assert allowance.monthly.value_at(date(2026, 1, 1)) == amount
        assert allowance.replaced_by == "second_level_premium"
        assert allowance.paid_when_unstated
        assert allowance.months_per_year == 13
        assert allowance.tfr_relevant
        assert not allowance.in_global_pay
    assert expected["I"] * 13 == Decimal(390)
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    assert "GP_PDR_SOSTITUTIVO" in supplements.hourly_base_excluded
