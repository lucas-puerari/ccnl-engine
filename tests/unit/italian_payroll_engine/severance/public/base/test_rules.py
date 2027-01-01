"""TFR-only allowances of a public pay chain, with and without the absence filter."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.severance.public.base.rules import tfr_only_pay

_D = Decimal
_SCHOOL = load_ccnl("istruzione-ricerca-aran")
_LEVEL = _SCHOOL.level_by_code("COLLABORATORE_SCOLASTICO")
_CIA = next(a for a in _LEVEL.fixed_allowances if a.code == "CIA")


def test_tfr_only_pay_counts_an_allowance_the_absence_filter_leaves_out() -> None:
    """The CIA is TFR-only: a default call counts its 88.80, the absence call not.

    With its absence flag switched off, only the default reading, which counts
    every TFR-only allowance, includes the monthly 88.80.
    """
    not_absence = _CIA.model_copy(update={"absence_relevant": False})
    chain = MonthlyPayChain(_D("1514.59"), _D(0), ((not_absence, _D("88.80")),))
    assert tfr_only_pay(chain, _SCHOOL.meta) == _D("88.80")
    assert tfr_only_pay(chain, _SCHOOL.meta, absence_only=True) == _D(0)
