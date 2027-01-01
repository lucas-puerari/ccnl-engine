"""Conversions of the increments into FOPEN: their own cadence and refusals.

Elettrico: a conversion every 12 months, ten at most, while the CCNL matures
an increment every 24 months, five at most.  Level Q in March 2026: 27.80 an
increment.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PensionFundEnrolment,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.pension_fund.conversion.services import (
    converted_seniority,
    kept_seniority_months,
    seniority_conversion,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_SINCE = date(2021, 3, 1)  # 60 months in March 2026


def _request(
    fund: str = "FOPEN", since: date = _SINCE, asked_on: date | None = None
) -> PeriodCalculationRequest:
    enrolment = PensionFundEnrolment(
        fund,
        Decimal("0.0135"),
        tfr_to_fund=True,
        seniority_to_fund=True,
        seniority_converted_on=asked_on,
    )
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            pension_fund=enrolment,
            employment_period=EmploymentPeriod(since),
            seniority=SeniorityFact.since(since, SenioritySource.EMPLOYER_RECORDS),
        ),
    )


@pytest.mark.parametrize(
    ("ccnl_id", "fund", "since", "words"),
    [
        (
            "commercio-confcommercio",
            "FONTE",
            _SINCE,
            "FONTE converts no seniority increment",
        ),
        (
            "elettrico-elettricita-futura",
            "FOPEN",
            date(2019, 12, 31),
            "state PensionFundEnrolment.seniority_converted_on",
        ),
    ],
    ids=["fund-without-conversion", "hired-before-without-the-day"],
)
def test_an_option_the_fund_cannot_apply_is_refused(
    ccnl_id: str, fund: str, since: date, words: str
) -> None:
    """The worker opted: the error says what is wrong with it."""
    with pytest.raises(InvalidInputError, match=words):
        seniority_conversion(load_ccnl(ccnl_id), _request(fund, since))


def test_the_months_at_the_request_are_those_kept() -> None:
    """From 1 March 2021 to a request of 1 September 2023: 30 months."""
    assert kept_seniority_months(_request(asked_on=date(2023, 9, 1))) == 30


@pytest.mark.parametrize(
    ("asked_on", "count"),
    [(None, 5), (date(2023, 9, 1), 3)],
    ids=["none-kept", "one-increment-kept"],
)
def test_a_conversion_with_its_own_cadence_counts_from_the_last_kept(
    asked_on: date | None, count: int
) -> None:
    """60 months by 12 are 5; with one of 24 months kept, (60 - 24) / 12 = 3."""
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=_request(asked_on=asked_on),
            contract=SimpleNamespace(
                ccnl=load_ccnl("elettrico-elettricita-futura"),
                level=SimpleNamespace(code="Q"),
                tctx=SimpleNamespace(competence=date(2026, 3, 1)),
            ),
            worker_category=None,
        ),
    )

    assert converted_seniority(ctx) == Decimal("27.80") * count


def test_the_kept_increments_take_their_months_off_the_maximum() -> None:
    """Since 2011, asked in March 2016: two kept, 48 months taken.

    Left of the ten: 10 - 48 / 12 = 6, under the (180 - 48) / 12 = 11 matured.
    """
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=_request(since=date(2011, 3, 1), asked_on=date(2016, 3, 1)),
            contract=SimpleNamespace(
                ccnl=load_ccnl("elettrico-elettricita-futura"),
                level=SimpleNamespace(code="Q"),
                tctx=SimpleNamespace(competence=date(2026, 3, 1)),
            ),
            worker_category=None,
        ),
    )

    assert converted_seniority(ctx) == Decimal("27.80") * 6
