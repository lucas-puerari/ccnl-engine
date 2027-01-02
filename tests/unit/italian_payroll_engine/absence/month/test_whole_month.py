"""What a month wholly without pay leaves: the elements no quota counts.

The general rule: such a month owes nothing, the elements out of the daily
quota included.  One day paid, also a holiday on a day off, keeps them.  The
clauses that owe an element all the same are the exceptions of the data.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.month.rules import (
    month_pay,
    outside_tfr,
    whole_month_pay,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_D = Decimal
_ELEMENT = load_ccnl("commercio-confcommercio").levels[0].fixed_allowances[0]


def _element(code: str, **flags: bool) -> Allowance:
    return Allowance.model_validate(_ELEMENT.model_dump() | {"code": code} | flags)


def _terms(*, holiday_paid: bool = False) -> HourlyTerms:
    out = {"absence_relevant": False}
    chain = MonthlyPayChain(
        base=_D("1000.00"),
        seniority=_D("100.00"),
        allowances=(
            (_element("IN"), _D("1.00")),
            (_element("IN_NO_TFR", tfr_relevant=False), _D("2.00")),
            (_element("OUT", **out), _D("4.00")),
            (_element("OUT_NO_TFR", **out, tfr_relevant=False), _D("8.00")),
            (_element("OWED", **out, owed_without_pay=True), _D("16.00")),
            (
                _element("OWED_NO_TFR", **out, owed_without_pay=True).model_copy(
                    update={"tfr_relevant": False}
                ),
                _D("32.00"),
            ),
            (_element("KIND", in_kind=True), _D("64.00")),
        ),
    )
    return HourlyTerms(pay_chain=chain, holiday_paid=holiday_paid)


def test_the_pay_lost_holds_all_but_what_is_owed() -> None:
    """1,100 + 1 + 2 + 4 + 8 = 1,115.00, of which 2 + 8 out of the TFR."""
    terms = _terms()
    assert whole_month_pay(terms) == _D("1115.00")
    assert outside_tfr(terms) == _D("10.00")
    assert month_pay(terms) == _D("1103.00")


def test_with_a_holiday_paid_the_pay_lost_is_the_pay_of_the_quotas() -> None:
    """1,100 + 1 + 2 = 1,103.00, of which 2 out of the TFR."""
    terms = _terms(holiday_paid=True)
    assert whole_month_pay(terms) == month_pay(terms) == _D("1103.00")
    assert outside_tfr(terms) == _D("2.00")


def test_a_run_without_pay_loses_nothing() -> None:
    """Terms without a pay chain."""
    assert whole_month_pay(HourlyTerms()) == outside_tfr(HourlyTerms()) == _D(0)


def test_only_an_element_out_of_the_quotas_can_be_owed_without_pay() -> None:
    """An element the days of absence reduce cannot survive all of them."""
    with pytest.raises(
        ValueError, match=r"allowance X: owed_without_pay needs no absence_relevant "
    ):
        _element("X", owed_without_pay=True)


def test_the_steps_out_of_the_tfr_are_lost_but_were_never_in_it() -> None:
    """Of 100.00 of seniority, 40.00 out of the base: 2 + 40 in a paid holiday."""
    terms = _terms(holiday_paid=True)
    chain = present(terms.pay_chain)
    steps = replace(chain, seniority_outside_tfr=_D("0.4"))
    assert outside_tfr(replace(terms, pay_chain=steps)) == _D("42.00")
