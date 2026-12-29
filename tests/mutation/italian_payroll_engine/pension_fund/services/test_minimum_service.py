"""A fund that owes its contributions after months of service."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PensionFundEnrolment,
    Permanent,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_UNKNOWN = "pension_fund_service_unknown"
_JOINED = date(2026, 3, 10)


def _run(
    month: int,
    period: EmploymentPeriod | None,
    *,
    enrolled_on: date | None = _JOINED,
    ccnl_id: str = "farmacie-private-h121",
    level_code: str = "2",
) -> PeriodResult:
    return regular_period(
        month=month,
        employment=Employment(
            ccnl_id=ccnl_id,
            level_code=level_code,
            seniority=new_hire(),
            contract_type=Permanent(),
            employment_period=period,
            pension_fund=PensionFundEnrolment(
                "FONTE", Decimal("0.0055"), tfr_to_fund=True, enrolled_on=enrolled_on
            ),
        ),
    )


def _worker(result: PeriodResult) -> Decimal:
    decisions = {d.capability: d for d in result.decisions}
    amount = decisions["pension_fund_contribution"].inputs["employee"]
    assert isinstance(amount, Decimal)
    return amount


@pytest.mark.parametrize(
    ("hired", "month", "expected"),
    [
        (date(2025, 12, 31), 5, "0"),
        (date(2025, 12, 31), 6, "11.61"),
        (date(2026, 1, 1), 6, "0"),
        (date(2026, 1, 1), 7, "11.61"),
    ],
    ids=["december-may", "december-june", "january-june", "january-july"],
)
def test_the_first_month_past_the_service(
    hired: date, month: int, expected: str
) -> None:
    """The month in which the six months are completed is owed whole."""
    assert _worker(_run(month, EmploymentPeriod(hired))) == Decimal(expected)


def test_the_uninterrupted_service_counts_before_the_hiring() -> None:
    """Service since July 2025 of a worker hired in January: due at once."""
    period = EmploymentPeriod(
        date(2026, 1, 1), uninterrupted_service_started_on=date(2025, 7, 1)
    )
    assert _worker(_run(3, period)) == Decimal("11.61")


def test_no_service_is_a_blocker() -> None:
    """The rates are charged and the run waits for the hiring.

    The period itself is among the facts the run assumed.
    """
    result = _run(4, None)
    issues = [i for i in result.issues if i.code == _UNKNOWN]
    assert [(i.cause, i.blocks) for i in issues] == [(IssueCause.CONDITION, True)]
    (issue,) = issues
    assert issue.capability == "pension_fund_contribution"
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.message.startswith("the fund owes its contributions after months")
    assert issue.message.endswith("state Employment.employment_period")
    assert _worker(result) == Decimal("9.61")


def test_the_service_stated_is_not_missing() -> None:
    """A stated hiring, before and after the six months."""
    period = EmploymentPeriod(date(2026, 1, 1))
    for month in (3, 8):
        assert _UNKNOWN not in {i.code for i in _run(month, period).issues}


def test_a_fund_without_a_wait_needs_no_service() -> None:
    """Commercio: no minimum service, no missing fact."""
    result = _run(4, None, ccnl_id="commercio-confcommercio", level_code="4")
    assert _UNKNOWN not in {i.code for i in result.issues}


def test_the_day_of_joining_is_asked_in_the_first_month_due() -> None:
    """Joined on a day not stated: July carries the question, not January."""
    period = EmploymentPeriod(date(2026, 1, 1))
    asked = [
        month
        for month in (1, 6, 7, 8)
        if "pension_fund_enrolled_on_unknown"
        in {i.code for i in _run(month, period, enrolled_on=None).issues}
    ]
    assert asked == [7]
