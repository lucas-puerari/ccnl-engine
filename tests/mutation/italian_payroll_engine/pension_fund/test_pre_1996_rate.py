"""The employer rate of a fund for a worker first insured before 1996."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import PensionFundEnrolment
from italian_payroll_engine.pension_fund.enrolment.rules import employer_series

_FUND = load_ccnl("energia-petrolio-confindustria").parameters.employer_funds[0]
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
    assert series.value_at(date(2026, 5, 1)) == Decimal(rate)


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
