"""TFR-only allowances of a public pay chain, with and without the absence filter."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.severance.public.base.rules import tfr_only_pay

_D = Decimal
_SCHOOL = load_ccnl("istruzione-ricerca-aran")
_LEVEL = _SCHOOL.level_by_code("COLLABORATORE_SCOLASTICO")
_CIA = next(a for a in _LEVEL.fixed_allowances if a.code == "CIA")


@pytest.mark.parametrize(
    ("absence_relevant", "in_kind", "expected"),
    [(True, False, _D("88.80")), (False, False, _D(0)), (True, True, _D(0))],
)
def test_absence_tfr_only_pay_counts_only_absence_relevant_cash_allowances(
    absence_relevant: bool, in_kind: bool, expected: Decimal
) -> None:
    """Ordinary pay includes the TFR-only allowance; absence pay filters it."""
    allowance = Allowance.model_validate({
        **_CIA.model_dump(),
        "absence_relevant": absence_relevant,
        "in_kind": in_kind,
    })
    chain = MonthlyPayChain(_D("1514.59"), _D(0), ((allowance, _D("88.80")),))
    assert tfr_only_pay(chain, _SCHOOL.meta) == _D("88.80")

    absence_pay = tfr_only_pay(chain, _SCHOOL.meta, absence_only=True)

    assert isinstance(absence_pay, Decimal)
    assert absence_pay == expected
