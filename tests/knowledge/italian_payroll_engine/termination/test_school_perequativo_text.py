"""School equalisation outside both end-of-service contribution bases."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.severance.public.base.rules import tfr_only_pay

pytestmark = pytest.mark.census("istruzione-ricerca-aran")


def test_perequativo_remains_cash_but_never_enters_tfs_or_tfr() -> None:
    """Tabella C1 p. 245: 308.04/12 = 25.67; INPS 3224 §3, pp. 2-3.

    Of the 1,368.98 monthly cash, 25.67 is outside both severance bases.
    No 25.67 x 6.91% = 1.77 theoretical TFR accrues on the separate item.
    """
    ccnl = load_ccnl("istruzione-ricerca-aran")
    row = ccnl.level_by_code("COLLABORATORE_SCOLASTICO")
    item = next(a for a in row.fixed_allowances if a.code == "EP_0_8")
    day = date(2023, 1, 31)
    chain = MonthlyPayChain(
        row.base_salary.value_at(day), Decimal(0), ((item, item.monthly.value_at(day)),)
    )
    assert chain.base + chain.allowances_total == Decimal("1368.98")
    assert chain.tfr_excluded_total == Decimal("25.67")
    assert tfr_only_pay(chain, ccnl.meta) == Decimal(0)
    assert not item.monthly.applies_on(date(2023, 2, 1))
    assert row.base_salary.value_at(date(2023, 2, 1)) == Decimal("1368.98")
    assert all(
        not a.tfr_relevant
        for level in ccnl.levels
        for a in level.fixed_allowances
        if a.code.startswith("EP_")
    )
