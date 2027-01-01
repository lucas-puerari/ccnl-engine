"""The employers and the contracts a contractual fund is for."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Literal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.fund.health.coverage.models import FundScope
from italian_payroll_engine.fund.health.models import FundAmount
from italian_payroll_engine.inputs import Apprentice, Permanent


class _Fund(FundScope):
    rate_base: Literal["minimum", "listed_pay"] = "minimum"
    excludes_probation: bool = False
    employer: FundAmount | None = None
    reduced_employer: FundAmount | None = None
    employee: FundAmount | None = None
    reduced_employee: FundAmount | None = None


def _employer(
    sector: TaxSector | None = None,
    *,
    legacy: bool | None = None,
    subsector: str | None = None,
) -> EmployerProfile:
    return EmployerProfile(
        headcount=Headcount(20),
        inps_sector=sector,
        legacy_section_applicable=legacy,
        subsector=subsector,
    )


def test_a_fund_without_limits_is_for_everyone() -> None:
    """Any sector, section and contract."""
    fund = _Fund()

    assert fund.in_scope(_employer(), Permanent())
    assert fund.in_scope(
        _employer(TaxSector.INDUSTRIA, legacy=True, subsector="a"), Apprentice(1)
    )


def test_the_sector_must_be_stated_and_be_one_of_the_fund() -> None:
    """An unstated sector owes none."""
    fund = _Fund(inps_sectors=frozenset({TaxSector.TERZIARIO}))

    assert fund.in_scope(_employer(TaxSector.TERZIARIO), Permanent())
    assert not fund.in_scope(_employer(TaxSector.INDUSTRIA), Permanent())
    assert not fund.in_scope(_employer(), Permanent())


def test_the_legacy_section_is_left_out_when_stated() -> None:
    """An unstated section is the main one."""
    fund = _Fund(legacy_section_excluded=True)

    assert not fund.in_scope(_employer(legacy=True), Permanent())
    assert fund.in_scope(_employer(legacy=False), Permanent())
    assert fund.in_scope(_employer(), Permanent())


def test_the_apprentices_are_left_out_alone() -> None:
    """A permanent worker stays."""
    fund = _Fund(apprentices_excluded=True)

    assert not fund.in_scope(_employer(), Apprentice(1))
    assert fund.in_scope(_employer(), Permanent())


def test_the_subsectors_still_hold() -> None:
    """The limit of the sub-sectors is one of the scope."""
    fund = _Fund(excluded_subsectors=frozenset({"a"}))

    assert not fund.in_scope(_employer(subsector="a"), Permanent())
    assert fund.in_scope(_employer(subsector="b"), Permanent())


def test_a_scope_that_does_not_hold_together_is_refused() -> None:
    """The unlisted allowances need the listed pay, the arrears the probation."""
    codes = frozenset({"EDR"})

    with pytest.raises(ValueError, match="needs a rate_base of listed_pay"):
        _Fund(unlisted_allowances=codes)
    with pytest.raises(ValueError, match="probation_arrears needs excludes_probation"):
        _Fund(probation_arrears=True)
    listed = _Fund(unlisted_allowances=codes, rate_base="listed_pay")
    assert listed.unlisted_allowances == codes


def _arrears(name: str, share: FundAmount) -> _Fund:
    return _Fund.model_validate({
        "probation_arrears": True,
        "excludes_probation": True,
        "rate_base": "listed_pay",
        name: share,
    })


@pytest.mark.parametrize(
    "name", ["employer", "reduced_employer", "employee", "reduced_employee"]
)
def test_the_arrears_of_the_probation_are_of_rates_of_the_listed_pay(name: str) -> None:
    """A fixed amount would never be charged for the months gone by."""
    period = ValidityPeriod(
        valid_from=date(2025, 1, 1), valid_until=None, value=Decimal("0.03")
    )
    amount = TimeSeries(periods=(period,))
    message = "needs rates of a rate_base of listed_pay"

    assert _arrears(name, FundAmount(rate=amount)).probation_arrears
    for fixed in (FundAmount(monthly=amount), FundAmount(annual=amount)):
        with pytest.raises(ValueError, match=message):
            _arrears(name, fixed)
    with pytest.raises(ValueError, match=message):
        _Fund(probation_arrears=True, excludes_probation=True)
