"""Farmacie municipalizzate art. 13 cc. 3-3 bis: Sunday and holiday by yearly hours.

Before the renewal of 15 September 2026, 20% and 50% past the first 80 hours
of the calendar year; from it, 40% and 60% past the first 96.  The event
states which side of the threshold its hours are on (service): the rate
beyond is 2.5 times the rate within until 14 September 2026, 1.5 times from
15 September.  The trasferta (art. 26 c. 3 c) pays 1.5% of the monthly pay
only for a night away.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.period.facts.inputs import PeriodFacts
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.event_kinds import HolidayWorkKind
from italian_payroll_engine.working_time.inputs import HolidayWorkEvent

_HIRED = date(2024, 1, 1)


def _run(month: int, *events: object) -> object:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="farmacie-municipalizzate-assofarm",
                level_code="3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=events),  # type: ignore[arg-type]
        )
    )


def _sunday(month: int, service: str | None) -> Decimal:
    event = HolidayWorkEvent(
        date(2026, month, 7),
        hours=Decimal(8),
        kind=HolidayWorkKind.SUNDAY,
        service=service,
    )
    result = _run(month, event)
    (decision,) = (
        d
        for d in result.decisions  # type: ignore[attr-defined]
        if d.capability == "holiday_work"
    )
    assert isinstance(decision.amount, Decimal)
    return decision.amount


@pytest.mark.parametrize(
    ("month", "ratio"),
    [(6, Decimal("2.5")), (10, Decimal("1.5"))],
    ids=["20-50-before", "40-60-after"],
)
def test_the_rate_beyond_the_yearly_hours(month: int, ratio: Decimal) -> None:
    """The beyond rate over the within rate, before and after the renewal."""
    within = _sunday(month, "within_yearly_hours")
    beyond = _sunday(month, "beyond_yearly_hours")
    assert abs(beyond - within * ratio) <= Decimal("0.02")


def test_a_sunday_without_its_service_is_rejected() -> None:
    """The CCNL pays Sunday hours by the yearly threshold: unstated, it blocks."""
    with pytest.raises(InvalidInputError, match="sunday work by the service"):
        _sunday(10, None)


def test_the_service_of_a_holiday_must_be_a_code() -> None:
    """A blank service is rejected."""
    with pytest.raises(InvalidInputError, match=r"HolidayWorkEvent\.service"):
        HolidayWorkEvent(date(2026, 10, 4), hours=Decimal(8), service=" ")


@pytest.mark.parametrize(("overnight", "paid"), [(False, False), (True, True)])
def test_the_trasferta_pays_only_a_night_away(overnight: bool, paid: bool) -> None:
    """1.5% of the monthly pay for a night away; nothing for a day trip."""
    event = TravelAllowanceEvent(
        event_date=date(2026, 10, 7),
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        overnight=overnight,
        travel_hours=Decimal(0),
        tfr_base="none",
    )
    result = _run(10, event)
    (decision,) = (
        d
        for d in result.decisions  # type: ignore[attr-defined]
        if d.capability == "travel_allowance"
    )
    assert (decision.inputs["daily_amount"] > 0) is paid
