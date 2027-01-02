"""Annual leave of the civil police by length of service and working week."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("forze-polizia-ordinamento-civile")


def _accrued(
    service_from: date, week: int, hired: date | None = None
) -> dict[LeaveBucket, Decimal]:
    result = commercio_run(
        ccnl_id="forze-polizia-ordinamento-civile",
        level_code="AGENTE",
        full_time_week_days=week,
        employment_period=EmploymentPeriod(hired or service_from),
        seniority=SeniorityFact.since(service_from, SenioritySource.EMPLOYER_RECORDS),
    )
    return {b.bucket: b.accrued for b in result.leave_balances}


@pytest.mark.parametrize(
    ("since", "five", "six"),
    [
        pytest.param(date(2025, 1, 1), 26, 30, id="first-three-years"),
        pytest.param(date(2020, 1, 1), 28, 32, id="after-three"),
        pytest.param(date(2010, 1, 1), 32, 37, id="over-fifteen"),
        pytest.param(date(2000, 1, 1), 39, 45, id="over-twenty-five"),
    ],
)
def test_annual_days_by_service(since: date, five: int, six: int) -> None:
    """D.P.R. 395/1995 art. 14 cc. 2 and 5: March credits a twelfth of the year.

    The four rest days of c. 4 are 4 x 36/5 = 28.8 hours, or 4 x 36/6 = 24.
    """
    for week, days, rest in ((5, five, "28.8"), (6, six, "24")):
        accrued = _accrued(since, week)
        assert accrued[LeaveBucket.FERIE] == Decimal(days) / 12
        assert accrued[LeaveBucket.EX_FESTIVITA] == Decimal(rest) / 12


@pytest.mark.parametrize(
    ("hired", "days"), [(date(2026, 3, 16), 26), (date(2026, 3, 18), 0)]
)
def test_a_fraction_over_fifteen_days_is_a_whole_month(hired: date, days: int) -> None:
    """Art. 14 c. 6: 16 days from 16 March are a month, 14 from the 18th none."""
    accrued = _accrued(hired, 5)
    assert accrued.get(LeaveBucket.FERIE, Decimal(0)) == Decimal(days) / 12
