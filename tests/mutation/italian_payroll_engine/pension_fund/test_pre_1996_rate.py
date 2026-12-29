"""The employer rate of a fund for a worker first insured before 1996."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import PensionFundEnrolment
from italian_payroll_engine.pension_fund.enrolment.rules import employer_series
from italian_payroll_engine.pension_fund.models import ComplementaryPensionRules
from italian_payroll_engine.pension_fund.rules import resolve_terms

_CCNL = load_ccnl("energia-petrolio-confindustria")
_FUND = _CCNL.parameters.employer_funds[0]
_DAY = date(2026, 5, 1)
_RULES = ComplementaryPensionRules(
    deduction_cap=Decimal("5300.00"), solidarity_rate=Decimal("0.10")
)
_ENROLMENT = PensionFundEnrolment("FONDENERGIA", Decimal("0.02"), tfr_to_fund=True)


@pytest.mark.parametrize(
    ("first_enrolled_on", "rate"),
    [
        (None, "0.02775"),
        (date(1995, 12, 31), "0.02725"),
        (date(1996, 1, 1), "0.02775"),
    ],
    ids=["not_stated", "last_day_before", "first_day"],
)
def test_the_cohort_picks_the_series(first_enrolled_on: date | None, rate: str) -> None:
    """The rate of 1995 ends with the year; an unknown day keeps the base rate."""
    series = employer_series(
        _FUND,
        _ENROLMENT,
        apprentice=False,
        erc=None,
        first_enrolled_on=first_enrolled_on,
    )
    assert series.value_at(_DAY) == Decimal(rate)


def test_a_fund_without_the_rate_ignores_the_cohort() -> None:
    """A fund with one rate pays it to every cohort."""
    fund = _FUND.model_copy(update={"pre_1996_rate": None})
    series = employer_series(
        fund,
        _ENROLMENT,
        apprentice=False,
        erc=None,
        first_enrolled_on=date(1990, 1, 1),
    )
    assert series is fund.rate


def test_the_rate_is_among_the_series_a_run_may_read() -> None:
    """The provenance and the limitations see it by its key."""
    assert dict(_FUND.rate_series())["pre_1996_rate"] is _FUND.pre_1996_rate


@pytest.mark.parametrize(
    ("first_enrolled_on", "rate", "unknown"),
    [
        (None, "0.02775", True),
        (date(1995, 12, 31), "0.02725", False),
        (date(1996, 1, 1), "0.02775", False),
    ],
    ids=["not_stated", "last_day_before", "first_day"],
)
def test_the_terms_read_the_first_insurance(
    first_enrolled_on: date | None, rate: str, unknown: bool
) -> None:
    """The terms carry the rate of the cohort and whether it is known."""
    terms = resolve_terms(
        _CCNL,
        _ENROLMENT,
        None,
        _DAY,
        _RULES,
        apprentice=False,
        first_enrolled_on=first_enrolled_on,
    )
    assert terms.employer_rate == Decimal(rate)
    assert terms.employee_min_rate == Decimal("0.02")
    assert terms.pre_1996_unknown is unknown


def test_a_fund_without_the_rate_never_asks_the_first_insurance() -> None:
    """Assorisorse: the same fund at one rate."""
    ccnl = load_ccnl("attivita-minerarie-assorisorse")
    enrolment = PensionFundEnrolment("FONDENERGIA", Decimal("0.012"), tfr_to_fund=True)
    terms = resolve_terms(ccnl, enrolment, None, _DAY, _RULES, apprentice=False)
    assert terms.pre_1996_unknown is False


def test_a_day_before_the_rate_names_the_fund_and_the_day() -> None:
    """The error of a run before the first period of the fund."""
    with pytest.raises(InvalidInputError) as raised:
        resolve_terms(
            _CCNL, _ENROLMENT, None, date(2025, 6, 30), _RULES, apprentice=False
        )
    assert str(raised.value) == (
        "pension fund FONDENERGIA has no employer rate on 2025-06-30"
    )
    assert raised.value.feature == "pension_fund"


def test_a_year_without_rules_names_the_day() -> None:
    """The error of a tax year without complementary pension rules."""
    with pytest.raises(InvalidInputError) as raised:
        resolve_terms(_CCNL, _ENROLMENT, None, _DAY, None, apprentice=False)
    assert str(raised.value) == (
        "no complementary pension rules for the tax year of 2026-05-01"
    )
    assert raised.value.feature == "pension_fund"
