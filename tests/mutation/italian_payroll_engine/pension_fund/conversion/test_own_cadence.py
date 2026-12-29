"""A conversion with its own cadence: Elettrici, one amount a year up to ten.

Level BS, 19.18 EUR an amount and 31.97 an increment of 24 months, at most
five.  An increment kept in the pay takes two of the ten years.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PensionFundEnrolment,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_AMOUNT = Decimal("19.18")
_FIXED = Decimal("23.00")


def _january(
    hired: date,
    *,
    since: date | None = None,
    asked_on: date | None = None,
    to_fund: bool | None = None,
    rate: str = "0.0135",
) -> PeriodResult:
    return regular_period(
        month=1,
        employment=Employment(
            ccnl_id="elettrico-elettricita-futura",
            level_code="BS",
            seniority=SeniorityFact.since(
                since or hired, SenioritySource.EMPLOYER_RECORDS
            ),
            employment_period=EmploymentPeriod(hired),
            contract_type=Permanent(),
            pension_fund=PensionFundEnrolment(
                "FOPEN",
                Decimal(rate),
                tfr_to_fund=True,
                enrolled_on=hired,
                seniority_to_fund=to_fund,
                seniority_converted_on=asked_on,
            ),
        ),
    )


def _fixed(result: PeriodResult) -> object:
    decision = next(
        d for d in result.decisions if d.capability == "pension_fund_contribution"
    )
    return decision.inputs["contractual"]


@pytest.mark.parametrize(
    ("since", "count"),
    [
        (date(2025, 1, 2), 0),
        (date(2025, 1, 1), 1),
        (date(2022, 1, 1), 4),
        (date(2016, 1, 1), 10),
        (date(2010, 1, 1), 10),
    ],
    ids=["a_day_short", "one_year", "four_years", "ten_years", "sixteen_years"],
)
def test_one_amount_a_year_up_to_ten(since: date, count: int) -> None:
    """Hired from 2020; the recognised service may be longer."""
    hired = max(since, date(2020, 1, 1))
    assert _fixed(_january(hired, since=since)) == count * _AMOUNT + _FIXED


@pytest.mark.parametrize(
    ("hired", "asked_on", "count"),
    [
        (date(2019, 1, 1), date(2020, 6, 1), 7),
        (date(2017, 1, 1), date(2024, 6, 1), 3),
        (date(2016, 1, 1), date(2022, 6, 1), 4),
        (date(2013, 1, 1), date(2022, 6, 1), 2),
        (date(2005, 1, 1), date(2022, 6, 1), 0),
    ],
    ids=["none_kept", "three_kept", "capped", "four_kept", "all_five_kept"],
)
def test_an_increment_kept_takes_two_years(
    hired: date, asked_on: date, count: int
) -> None:
    """Ten years less two for each increment matured before the request."""
    result = _january(hired, asked_on=asked_on, to_fund=True)
    assert _fixed(result) == count * _AMOUNT + _FIXED


def test_the_request_of_an_older_worker_needs_its_day() -> None:
    """The message names the first hiring of the rule and the fund."""
    with pytest.raises(InvalidInputError) as raised:
        _january(date(2019, 12, 31), to_fund=True)
    assert str(raised.value) == (
        "a worker hired before 2020-01-01 keeps the seniority increments matured "
        "before the request to FOPEN: state "
        "PensionFundEnrolment.seniority_converted_on"
    )
    assert raised.value.feature == "pension_fund"


def test_the_tfr_alone_owes_the_amounts_converted_by_rule() -> None:
    """Four amounts, without the 23.00 and the rates."""
    assert _fixed(_january(date(2022, 1, 1), rate="0")) == 4 * _AMOUNT
