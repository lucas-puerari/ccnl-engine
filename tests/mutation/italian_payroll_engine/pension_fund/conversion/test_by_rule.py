"""The hirings whose increments a fund converts by rule."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    NoPensionFund,
    PensionFundEnrolment,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.pension_fund.conversion.services import (
    seniority_conversion,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_ELECTRICITY = load_ccnl("elettrico-elettricita-futura")
_OLD, _FIRST_DAY = date(2019, 12, 1), date(2020, 1, 1)


def _request(
    hired: date | None,
    since: date | None = None,
    to_fund: bool | None = None,
    enrolled: bool = True,
) -> PeriodCalculationRequest:
    member = PensionFundEnrolment(
        "FOPEN", Decimal("0.0135"), tfr_to_fund=True, seniority_to_fund=to_fund
    )
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            pension_fund=member if enrolled else NoPensionFund(),
            employment_period=None
            if hired is None
            else SimpleNamespace(started_on=hired),
            seniority=None
            if since is None
            else SeniorityFact.since(since, SenioritySource.PAYSLIP),
        ),
    )


@pytest.mark.parametrize(
    ("request_", "converted"),
    [
        (_request(_FIRST_DAY), True),
        (_request(_FIRST_DAY, to_fund=True), True),
        (_request(_FIRST_DAY, to_fund=False), False),
        (_request(_FIRST_DAY, enrolled=False), False),
        (_request(_OLD), False),
        (_request(_FIRST_DAY, since=_OLD), True),
        (_request(_OLD, since=date(2021, 1, 1)), False),
        (_request(None, since=_FIRST_DAY), True),
        (_request(None, since=date(2021, 1, 1)), True),
        (_request(None, since=_OLD), False),
        (_request(None, since=date(2019, 12, 31)), False),
        (_request(None), False),
    ],
    ids=[
        "first_day",
        "stated",
        "option_for_the_increments",
        "not_enrolled",
        "hired_before",
        "older_recognised_service",
        "younger_recognised_service",
        "service_from_the_first_day",
        "service_after",
        "service_before",
        "service_from_the_day_before",
        "nothing_stated",
    ],
)
def test_the_hiring_decides(
    request_: PeriodCalculationRequest, converted: bool
) -> None:
    """The hiring first, the recognised service without one."""
    result = seniority_conversion(_ELECTRICITY, request_)
    assert (result is not None) is converted
