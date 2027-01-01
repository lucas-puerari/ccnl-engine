"""The CIGS of a craft firm in an indotto (D.Lgs. 148/2015 artt. 20 and 23)."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.contribution.cigs.models import with_cigs_indotto
from italian_payroll_engine.sector.loaders import load_year_rules

_RATES = load_year_rules(2026, TaxSector.ARTIGIANATO, 20).inps
assert _RATES is not None
_EMPLOYEE, _EMPLOYER = Decimal("0.003"), Decimal("0.006")


def test_a_firm_of_the_indotto_pays_0_60_and_the_worker_0_30() -> None:
    """More than fifteen employees: 0.90% in all, on every employer rate."""
    assert _RATES is not None
    raised = with_cigs_indotto(_RATES, indotto=True, headcount=16)

    assert raised.employee_rate == _RATES.employee_rate + _EMPLOYEE
    assert raised.employer_rate == _RATES.employer_rate + _EMPLOYER
    assert raised.employer_rate_by_category == {
        category: rate + _EMPLOYER
        for category, rate in _RATES.employer_rate_by_category.items()
    }


@pytest.mark.parametrize(("indotto", "headcount"), [(True, 15), (False, 16)])
def test_the_others_pay_the_rates_of_the_tier(*, indotto: bool, headcount: int) -> None:
    """Fifteen employees are not more than fifteen."""
    assert _RATES is not None
    assert with_cigs_indotto(_RATES, indotto, headcount) is _RATES


def test_an_unstated_indotto_is_left_open() -> None:
    """The rates are unchanged and flagged for a missing fact."""
    assert _RATES is not None
    open_ = with_cigs_indotto(_RATES, indotto=None, headcount=16)

    assert open_.cigs_indotto_open is True
    assert open_.employer_rate == _RATES.employer_rate
    assert open_.employee_rate == _RATES.employee_rate
