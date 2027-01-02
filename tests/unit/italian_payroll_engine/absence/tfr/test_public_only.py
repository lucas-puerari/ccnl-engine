"""Track the TFR-only part of an absence separately from the whole loss."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.month.models import MonthDeduction
from italian_payroll_engine.absence.policies import AbsenceQuota
from italian_payroll_engine.absence.tfr import rules
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.severance.public.base.rules import tfr_only_codes
from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

_D = Decimal
_FIRST = date(2026, 3, 1)
_LAST = date(2026, 3, 31)
_SCHOOL = load_ccnl("istruzione-ricerca-aran")
_LEVEL = _SCHOOL.level_by_code("COLLABORATORE_SCOLASTICO")
_CIA = next(a for a in _LEVEL.fixed_allowances if a.code == "CIA")
_CHAIN = MonthlyPayChain(_D("1514.59"), _D(0), ((_CIA, _D("88.80")),))
_TERMS = HourlyTerms(
    ccnl=_SCHOOL,
    level_code=_LEVEL.code,
    chain=_CHAIN,
    pay_chain=_CHAIN,
    employed=(_FIRST, _LAST),
)


@pytest.mark.parametrize(
    ("last", "amount"), [(_LAST, "88.80"), (date(2026, 3, 10), "29.60")]
)
def test_indemnity_replaces_cia_for_its_dates(last: date, amount: str) -> None:
    """The signed half-table indemnity contains none of the monthly 88.80 CIA."""
    event = AbsenceEvent(
        _FIRST, _D(80), end_date=last, reason="criminal_case_suspension"
    )
    priced = replace(event, hourly_rate=_D(3))
    assert rules.tfr_only_deducted(event, priced, _TERMS) == _D(amount)
    terms = replace(_TERMS, month_chain=_CHAIN)
    assert rules.tfr_only_deducted(event, priced, terms) == _D(amount)


def test_only_whole_month_deduction_takes_the_entire_allowance() -> None:
    """Against whole-month terms, a caller rate still identifies no allowance."""
    event = AbsenceEvent(_FIRST, _D(20), end_date=_LAST)
    priced = replace(event, hourly_rate=_D("80.1695"))
    terms = replace(
        _TERMS, deduction=MonthDeduction(_D("1603.39"), True, _D("1603.39"), 0)
    )
    assert rules.tfr_only_deducted(event, priced, terms) == _D("88.80")
    assert rules.tfr_only_deducted(priced, priced, terms) == 0
    assert rules.tfr_only_deducted(event, priced, HourlyTerms()) == 0
    assert rules.tfr_only_deducted(event, priced, replace(terms, pay_chain=None)) == 0
    assert (
        rules.tfr_only_deducted(
            event, priced, replace(terms, pay_chain=replace(_CHAIN, allowances=()))
        )
        == 0
    )


@pytest.mark.parametrize("basis", ["with_cia", "without_cia", "empty"])
def test_partial_quota_loses_only_allowances_in_its_base(
    monkeypatch: pytest.MonkeyPatch, basis: str
) -> None:
    """A 1/30 deduction removes 88.80 / 30 = 2.96 only if CIA was in it."""
    includes_cia = basis == "with_cia"
    monthly = _D({"with_cia": "1603.39", "without_cia": "1514.59", "empty": "0"}[basis])
    table = (("ordinary", _D("1514.59")),) if monthly else ()
    parts = (*table, *(("CIA", _D("88.80")),) * includes_cia)
    rate = monthly / 30
    base = HourlyBase(
        rate, monthly, _D(30), HourlyBaseMethod.GROSS_INCL_ALLOWANCES, parts
    )
    quota = AbsenceQuota(rate, rate, DailyDivisorMethod.BY_30, _D(30), _D(1), base)
    resolve = Mock(return_value=quota)
    monkeypatch.setattr(rules, "resolve_absence", resolve)
    event = AbsenceEvent(_FIRST, _D(1), working_days=1)
    priced = replace(event, hourly_rate=rate)
    ordinary = _CIA.model_copy(update={"code": "ordinary"})
    pay_chain = replace(
        _CHAIN, allowances=(*_CHAIN.allowances, (ordinary, _D("1514.59")))
    )
    terms = replace(
        _TERMS, pay_chain=pay_chain, deduction=MonthDeduction(rate, False, monthly, 1)
    )
    assert rules.tfr_only_deducted(event, priced, terms) == (
        _D("2.96") if includes_cia else 0
    )
    resolve.assert_called_once_with(event, terms)
    assert rules.tfr_only_deducted(event, event, terms) == 0
    continues = Mock(return_value=True)
    monkeypatch.setattr(rules, "tfr_goes_on", continues)
    assert rules.tfr_only_deducted(event, priced, terms) == 0
    continues.assert_called_once_with(_SCHOOL, event)


def test_eligible_codes_are_read_from_agreement_metadata() -> None:
    """Fixed school elements include CIA but not the ordinary salary."""
    assert "CIA" in tfr_only_codes(_SCHOOL.meta)
    assert not tfr_only_codes(load_ccnl("aziende-termali-federterme").meta)
