"""A holiday on a Sunday, in the sickness of a worker who rests on Monday.

Turismo art. 127 c. 4 owes the day; the engine does not price it and says so.
1 November 2026 is a Sunday; 25 April 2027, a Sunday too, is paid on its own
by L. 260/1949 art. 5.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.absence.insured.inputs import WorkInjuryEvent
from ccnl_engine.calendar.holiday.loaders import load_national_holidays
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.sunday_holiday.absence.rules import (
    sunday_in_absence_issue,
)
from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.period.inputs import EmploymentPeriod
from ccnl_engine.employment.rest_day.inputs import Weekday
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId
from ccnl_engine.sickness.models import SicknessEpisode
from tests.mutation.ccnl_engine.sickness.test_handlers import _req

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.period.requests import PeriodCalculationRequest

_SICK = SicknessEpisode("s", date(2026, 10, 26), date(2026, 11, 10))
_HURT = WorkInjuryEvent(date(2026, 10, 26), date(2026, 11, 10))
_TURISMO = "turismo-federalberghi"


def _request(
    *events: object,
    month: int = 11,
    rest: Weekday = Weekday.MONDAY,
    slug: str = _TURISMO,
    level: str = "4",
) -> PeriodCalculationRequest:
    request = _req(month, *events, slug=slug, level=level)
    return replace(request, weekly_rest_day=rest)


def _issues(request: PeriodCalculationRequest) -> list[CalculationIssue]:
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    code = "sunday_holiday_in_absence_unpriced"
    return [i for i in result.issues if i.code == code]


@pytest.mark.parametrize("event", [_SICK, _HURT], ids=["sick", "hurt"])
def test_the_run_is_incomplete_and_says_what_is_missing(event: object) -> None:
    """The day, the clause and the most that lacks; it blocks the payment."""
    (issue,) = _issues(_request(event))

    assert issue.capability == "sunday_holiday"
    assert issue.message == (
        "holiday on a Sunday in a sickness or work injury (2026-11-01) of a "
        "worker whose weekly rest is another day: Art. 127 cc. 1, 4 - Festività; "
        "Art. 128 c. 5 - IV novembre owes a whole day of pay, and the run counts "
        "the absence from Monday to Saturday and does not price that Sunday; what "
        "the day lacks to a whole one, up to the daily pay, is missing"
    )
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.cause is IssueCause.RULE
    assert issue.blocks


def test_a_day_of_two_absences_and_two_days() -> None:
    """The same Sunday once; a patron saint day on a Sunday next to it."""
    november = replace(
        _request(_SICK, _HURT, SicknessEpisode("t", _day(14), _day(16))),
        employer=EmployerProfile(headcount=Headcount(50), patron_saint_day="11-15"),
    )
    (issue,) = _issues(november)
    assert "(2026-11-01, 2026-11-15)" in issue.message


def _day(number: int) -> date:
    return date(2026, 11, number)


_LIBERATION = replace(
    _request(SicknessEpisode("s", date(2027, 4, 20), date(2027, 4, 30))),
    period_id=PeriodId(year=2027, month=4),
    payment_date=date(2027, 4, 27),
)


@pytest.mark.parametrize(
    "request_",
    [
        _request(_SICK, rest=Weekday.SUNDAY),
        _request(),
        _request(SicknessEpisode("s", _day(2), _day(10))),
        _request(SicknessEpisode("s", date(2026, 10, 1), _day(10)), month=10),
        _request(_SICK, slug="commercio-confcommercio"),
        _request(_SICK, slug="metalmeccanico-federmeccanica", level="C3"),
        replace(_request(_SICK), employment_period=EmploymentPeriod(date(2026, 11, 2))),
        _LIBERATION,
    ],
    ids=[
        "rest-on-sunday",
        "at-work",
        "from-the-monday",
        "fourth-of-october-not-listed",
        "sunday-paid-by-the-quota",
        "metalworkers",
        "hired-on-the-monday",
        "liberation-day-paid-by-law",
    ],
)
def test_nothing_is_missing(request_: PeriodCalculationRequest) -> None:
    """The day is not in the absence, not owed, or already paid."""
    assert _issues(request_) == []


def _with_rules(
    request: PeriodCalculationRequest, **changes: object
) -> CalculationIssue | None:
    """Run the rule on Turismo with other work rules, or with none.

    Returns:
        The issue, if any.
    """
    ccnl = load_ccnl(_TURISMO)
    assert ccnl.work_rules is not None
    work = ccnl.work_rules.model_copy(update=changes) if changes else None
    ctx = SimpleNamespace(
        contract=SimpleNamespace(ccnl=ccnl.model_copy(update={"work_rules": work})),
        request=request,
        repo=SimpleNamespace(load_national_holidays=load_national_holidays),
    )
    return sunday_in_absence_issue(cast("RunContext", ctx))


def test_a_ccnl_without_the_rules_of_the_absence() -> None:
    """No clause of the absence, no issue."""
    assert _with_rules(_request(_SICK)) is None
    assert _with_rules(_request(_SICK), sickness_rules=None) is None
    assert _with_rules(_request(_HURT), insured_absence=None) is None


def test_the_law_pays_the_statutory_sundays_of_a_ccnl_without_a_clause() -> None:
    """25 April 2027 has its quota; 1 November 2026 has none."""
    assert _with_rules(_LIBERATION, sunday_holidays=None) is None
    assert _with_rules(_request(_SICK), sunday_holidays=None) is not None


def test_a_clause_without_a_section_is_of_the_ccnl() -> None:
    """The message names the CCNL when the source gives no article."""
    rules = load_ccnl(_TURISMO).work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    holiday = rules.sickness_rules.holiday
    assert holiday is not None
    bare = holiday.provenance.model_copy(update={"location": None})
    sickness = rules.sickness_rules.model_copy(
        update={"holiday": holiday.model_copy(update={"provenance": bare})}
    )
    issue = _with_rules(_request(_SICK), sickness_rules=sickness)
    assert issue is not None
    assert "another day: the CCNL owes a whole day" in issue.message
