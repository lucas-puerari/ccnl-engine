"""What the days of an unpaid absence take off the TFR base.

Termali level 6, July 2026, hired in 2015: 1,426.73 a month, of which 10.32
of the EDR that art. 43 II keeps out of the TFR: the base of a full month is
1,416.41.  An hour is a 173.33rd: 5 days of 8 hours are 329.25, of which
329.25 x 10.32 / 1,426.73 = 2.38 are of the EDR.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.month.models import MonthDeduction
from italian_payroll_engine.absence.tfr.rules import tfr_beside_deduction
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_D = Decimal
_TERMALI = "aziende-termali-federterme"
_CCNL = load_ccnl(_TERMALI)
_EDR = next(a for a in _CCNL.level_by_code("6").fixed_allowances if not a.tfr_relevant)


def _absence(rate: str | None = None) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 7, 6),
        _D(40),
        end_date=date(2026, 7, 10),
        working_days=5,
        suspends_accrual=False,
        no_pay_due=False,
        hourly_rate=None if rate is None else _D(rate),
    )


def _terms(deduction: MonthDeduction | None = None, *, edr: bool = True) -> HourlyTerms:
    """Return 900 a month and, with ``edr``, 100 out of the TFR.

    Returns:
        The terms, with what the month settles.
    """
    chain = MonthlyPayChain(
        base=_D(900),
        seniority=_D(0),
        allowances=((_EDR, _D(100)),) if edr else (),
    )
    return HourlyTerms(
        ccnl=_CCNL, chain=chain, pay_chain=chain, level_code="6", deduction=deduction
    )


def test_a_tenth_of_the_deduction_was_never_in_the_base() -> None:
    """200.00 deducted, a tenth of the pay out of the TFR: 20.00 stay."""
    priced = replace(_absence(), hourly_rate=_D(5))
    assert tfr_beside_deduction(_absence(), priced, _terms()) == _D("-20.00")
    assert tfr_beside_deduction(_absence(), priced, _terms(edr=False)) == 0
    assert tfr_beside_deduction(priced, priced, _terms()) == 0


@pytest.mark.parametrize(("rate", "outside"), [("0", "0"), ("5", "-20.00")])
def test_a_daily_quota_leaves_out_the_cash_not_in_tfr(rate: str, outside: str) -> None:
    """An EUR 200 deduction includes EUR 20 EDR; a zero rate loses nothing."""
    work = present(_CCNL.work_rules)
    rules = present(work.absence_rules).model_copy(
        update={"daily_divisor_method": DailyDivisorMethod.BY_26}
    )
    ccnl = _CCNL.model_copy(
        update={"work_rules": work.model_copy(update={"absence_rules": rules})}
    )
    priced = replace(_absence(), hourly_rate=_D(rate))
    assert tfr_beside_deduction(_absence(), priced, replace(_terms(), ccnl=ccnl)) == _D(
        outside
    )


def test_an_hourly_quota_excluding_the_edr_leaves_decimal_zero() -> None:
    """The chain holds the EDR, but the quota uses only the EUR 900 base."""
    work = present(_CCNL.work_rules)
    rules = present(work.absence_rules).model_copy(
        update={
            "daily_divisor_method": DailyDivisorMethod.BY_HOURLY,
            "base_excluded": (_EDR.code,),
        }
    )
    ccnl = _CCNL.model_copy(
        update={"work_rules": work.model_copy(update={"absence_rules": rules})}
    )
    priced = replace(_absence(), hourly_rate=_D(5))
    delta = tfr_beside_deduction(_absence(), priced, replace(_terms(), ccnl=ccnl))
    assert (delta, type(delta)) == (_D(0), Decimal)


def test_what_the_month_settles_keeps_the_same_share() -> None:
    """An almost empty month: 20.00 stay of the 200.00, 7.00 in kind leave."""
    priced = replace(_absence(), hourly_rate=_D(5))
    found = MonthDeduction(_D(200), False, _D(1000), 1, in_kind=_D(7))
    terms = _terms(found)
    assert tfr_beside_deduction(_absence(), priced, terms) == _D("-13.00")


def test_a_whole_month_reads_what_the_month_says() -> None:
    """7.00 in kind less the 100.00 out of the TFR."""
    priced = replace(_absence(), hourly_rate=_D(25))
    found = MonthDeduction(
        _D(1000), True, _D(1000), 0, in_kind=_D(7), outside_tfr=_D(100)
    )
    assert tfr_beside_deduction(_absence(), priced, _terms(found)) == _D("-93.00")


@pytest.mark.census("sanita-privata-aiop-aris")
def test_a_deduction_of_an_allowance_alone_leaves_the_base_whole() -> None:
    """Sanità privata art. 34 n. 8: 3.85 of radiation allowance, out of the TFR."""
    ccnl = load_ccnl("sanita-privata-aiop-aris")
    (allowance,) = (
        a
        for a in ccnl.level_by_code("D").fixed_allowances
        if a.code == "IND_RISCHIO_RADIAZIONI"
    )
    chain = MonthlyPayChain(_D(900), _D(0), ((allowance, _D(100)),))
    terms = HourlyTerms(ccnl=ccnl, chain=chain, pay_chain=chain, level_code="D")
    visit = AbsenceEvent(
        date(2026, 3, 10), _D(1), working_days=1, reason="cup_medical_visit"
    )
    priced = replace(visit, hourly_rate=_D("3.85"))
    assert tfr_beside_deduction(visit, priced, terms) == _D("-3.85")
    unpaid = replace(visit, reason=None)
    assert tfr_beside_deduction(unpaid, priced, terms) == _D("-0.39")


def test_the_steps_out_of_the_tfr_stay_out() -> None:
    """Of 900 + 100 of seniority, half of it out: 5% of the 200.00 deducted."""
    chain = MonthlyPayChain(
        base=_D(900), seniority=_D(100), allowances=(), seniority_outside_tfr=_D("0.5")
    )
    terms = replace(_terms(), chain=chain, pay_chain=chain)
    priced = replace(_absence(), hourly_rate=_D(5))
    assert tfr_beside_deduction(_absence(), priced, terms) == _D("-10.00")
