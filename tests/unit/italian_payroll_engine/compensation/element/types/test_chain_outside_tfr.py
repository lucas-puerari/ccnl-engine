"""The steps and the extra months a closed list leaves out of the TFR.

Of 73.80 of seniority, 73.22 are out: with 50.00 of an allowance out of the
base, 123.22 of a month of 2,148.77 + 73.80 + 10.33 + 50.00.
"""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain

_D = Decimal
_LEVEL = load_ccnl("igiene-ambientale-utilitalia").level_by_code("C1")
_EDR, _MONTHLY = _LEVEL.fixed_allowances[:2]
_CHAIN = MonthlyPayChain(
    base=_D("2148.77"),
    seniority=_D("73.80"),
    allowances=((_EDR, _D("10.33")), (_MONTHLY, _D("50.00"))),
    seniority_outside_tfr=_D("73.22") / _D("73.80"),
    extra_months_outside_tfr=frozenset({13}),
)


def test_the_first_steps_leave_the_month() -> None:
    """73.22 and the allowance; half of them in half a month."""
    assert _CHAIN.tfr_excluded_total == _D("123.22")
    assert _CHAIN.scaled(_D("0.5")).tfr_excluded_total == _D("61.61")


def test_the_extra_month_in_the_list_keeps_every_step() -> None:
    """The 14th: 2,148.77 + 73.80, all in the base."""
    fourteenth = _CHAIN.for_extra_month(14)
    assert fourteenth.seniority == _D("73.80")
    assert fourteenth.outside_tfr is False
    assert fourteenth.tfr_excluded_total == 0


def test_the_extra_month_out_of_the_list_is_out_whole() -> None:
    """The 13th: 2,148.77 + 73.80 + 10.33 = 2,232.90 out of the base."""
    thirteenth = _CHAIN.for_extra_month(13)
    assert thirteenth.outside_tfr is True
    assert thirteenth.tfr_excluded_total == _D("2232.90")
    assert thirteenth.scaled(_D("0.5")).tfr_excluded_total == _D("1116.46")
