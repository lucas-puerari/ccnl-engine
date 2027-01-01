"""Direct checks of calendar-hour proration and working-day boundaries."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.hourly.month.models import MonthHours
from italian_payroll_engine.compensation.proration.month.results import CountedHours
from italian_payroll_engine.compensation.proration.month.services import (
    counted_month,
    covers_working_days,
)
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.facade import (
    AbsenceEvent,
    LeaveTakenEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_SLUG = "metalmeccanico-federmeccanica"
_APRIL = date(2026, 4, 1)


@pytest.mark.parametrize(
    ("month", "first", "last", "patron", "no_clause", "week_days", "rest", "covered"),
    [
        (1, 2, 31, None, True, None, Weekday.SUNDAY, True),
        (1, 3, 31, None, True, None, Weekday.SUNDAY, False),
        (4, 1, 29, "04-30", False, None, Weekday.SUNDAY, True),
        (4, 1, 29, "04-30", True, None, Weekday.SUNDAY, False),
        (10, 1, 30, None, False, None, Weekday.SUNDAY, True),
        (10, 1, 30, None, False, 6, Weekday.SUNDAY, False),
        (4, 1, 29, None, False, None, Weekday.THURSDAY, True),
    ],
)
def test_coverage(
    month: int,
    first: int,
    last: int,
    patron: str | None,
    *,
    no_clause: bool,
    week_days: int | None,
    rest: Weekday,
    covered: bool,
) -> None:
    """The span can omit only days off, including a listed patron holiday."""
    ccnl = load_ccnl(_SLUG)
    if no_clause:
        ccnl = ccnl.model_copy(update={"work_rules": None})
    request = _req(month)
    request = replace(
        request,
        employer=replace(request.employer, patron_saint_day=patron),
        weekly_rest_day=rest,
    )
    assert (
        covers_working_days(
            request,
            ccnl,
            (date(2026, month, first), date(2026, month, last)),
            week_days=week_days,
        )
        is covered
    )


@pytest.fixture
def agreement() -> CCNL:
    """Use a divisor of 173 with the ruleset name fallback.

    Returns:
        The bundled agreement without its ruleset identifier.
    """
    return load_ccnl(_SLUG).model_copy(update={"ruleset": None})


def _rules(ccnl: CCNL) -> MonthHours:
    """Return a five-day holiday quota with a printed three-place hourly rate.

    Returns:
        The month-hour settings for the test calendar.
    """
    work = ccnl.work_rules
    assert work is not None
    clause = work.sunday_holidays
    assert clause is not None
    holiday = ccnl.parameters.hourly_divisor.period_at(_APRIL)
    assert holiday is not None
    assert holiday.provenance is not None
    return MonthHours(
        holiday_week_days=5,
        base_places=3,
        provenance=clause.provenance,
        holiday_provenance=holiday.provenance,
    )


@pytest.mark.parametrize("partial", [False, True])
def test_calendar_and_stated_hours(agreement: CCNL, *, partial: bool) -> None:
    """April has 22 weekdays; Easter Monday is paid as a holiday, as is 25 April."""
    rules = _rules(agreement)
    request = _req(4)
    span = None
    if partial:
        span = (date(2026, 4, 6), date(2026, 4, 10))
        request = replace(
            request,
            employer=replace(request.employer, patron_saint_day="04-29"),
            events=(
                AbsenceEvent(date(2026, 4, 8), Decimal(2)),
                SicknessEpisode("single", date(2026, 4, 7), date(2026, 4, 7)),
                LeaveTakenEvent(date(2026, 4, 9), LeaveBucket.FERIE, Decimal(1)),
            ),
            weekly_hours=WeeklyHours(Decimal(30)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            work_pattern=WorkPattern(tuple(Decimal(h) for h in (6, 6, 7, 5, 6, 0, 0))),
            ordinary_hours_worked=ContributableHours(Decimal(15)),
        )
    found = counted_month(request, agreement, rules, span)
    basis = found.hourly
    assert isinstance(basis, CountedHours)
    assert found.span == span
    assert found.source == rules.provenance.location
    prefix = f"ccnl/{_SLUG}"
    assert found.rules == (
        (f"{prefix}:hourly_pay.month", rules.provenance),
        (f"{prefix}:hourly_divisor[2021-06-01]", rules.holiday_provenance),
        (f"{prefix}:hourly_pay.month.holiday_week_days", rules.holiday_provenance),
    )
    assert basis.base_places == 3
    assert basis.monthly == frozenset()
    assert basis.stated is partial
    assert basis.leave is partial
    if partial:
        # 7 + 5 + 6 ordinary hours minus two unpaid hours; Easter Monday
        # pays 6, and the sick Tuesday's 6 hours are kept only in the TFR.
        assert (basis.hours, basis.calendar, basis.holiday_hours, basis.kept) == (
            Decimal(15),
            Decimal(16),
            Decimal(6),
            Decimal(6),
        )
        assert (basis.divisor, basis.holiday_day, basis.whole) == (
            Decimal("129.75"),
            Decimal(6),
            Decimal(137),
        )
    else:
        assert (basis.hours, basis.calendar, basis.holiday_hours, basis.kept) == (
            Decimal(168),
            Decimal(168),
            Decimal(16),
            Decimal(0),
        )
        assert (basis.divisor, basis.holiday_day, basis.whole) == (
            Decimal(173),
            Decimal(8),
            Decimal(184),
        )


def test_six_day_month_keeps_the_holiday_hours_during_injury() -> None:
    """April has 24 working days at 6 h and two holiday quotas at 7.2 h."""
    ccnl = load_ccnl(_SLUG)
    ruleset = ccnl.ruleset
    assert ruleset is not None
    tasks = load_ccnl("portieri-fabbricati-confedilizia").parameters.task_allowances
    assert tasks is not None
    task = next(item for item in tasks.tasks if item.code == "cadastral_rooms")
    ccnl = ccnl.model_copy(
        update={
            "parameters": ccnl.parameters.model_copy(
                update={"task_allowances": tasks.model_copy(update={"tasks": (task,)})}
            ),
            "ruleset": ruleset.model_copy(update={"id": "ccnl/hourly-example"}),
        }
    )
    monday = date(2026, 4, 6)
    request = replace(
        _req(4, WorkInjuryEvent(date(2026, 4, 5), monday)),
        weekly_hours=WeeklyHours(Decimal(36)),
        full_time_week_days=6,
    )
    month = counted_month(request, ccnl, _rules(ccnl), (monday, date(2026, 4, 11)))
    basis = month.hourly
    assert isinstance(basis, CountedHours)
    assert (basis.hours, basis.holiday_hours, basis.kept, basis.whole) == (
        Decimal(30),
        Decimal(0),
        Decimal("7.2"),
        Decimal("158.4"),
    )
    assert basis.monthly == frozenset({"cadastral_rooms"})
    assert month.rules[0][0] == "ccnl/hourly-example:hourly_pay.month"


def test_divisor_absent_on_the_first_day_has_salary_scope(agreement: CCNL) -> None:
    """A 2 April effective date cannot supply the divisor for April 1."""
    divisor = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 4, 2),
                valid_until=None,
                value=Decimal(173),
            ),
        )
    )
    incomplete = agreement.model_copy(
        update={
            "parameters": agreement.parameters.model_copy(
                update={"hourly_divisor": divisor}
            ),
        }
    )
    with pytest.raises(MissingRuleError) as caught:
        counted_month(_req(4), incomplete, _rules(agreement), None)
    assert (caught.value.ruleset, caught.value.feature, caught.value.as_of) == (
        _SLUG,
        "base_salary",
        _APRIL,
    )


def test_coverage_excludes_an_unworked_thursday(agreement: CCNL) -> None:
    """April 30 is not worked under a six-slot week with Thursday off."""
    pattern = WorkPattern(tuple(Decimal(h) for h in (8, 8, 8, 0, 8, 8, 0)))
    request = replace(_req(4), work_pattern=pattern)
    assert covers_working_days(request, agreement, (_APRIL, date(2026, 4, 29)))


def test_caller_rate_is_rejected_at_its_event_index(agreement: CCNL) -> None:
    """A zero rate is supplied, even after an event with no rate."""
    request = _req(
        4,
        AbsenceEvent(_APRIL, Decimal(1)),
        AbsenceEvent(_APRIL, Decimal(1), hourly_rate=Decimal(0)),
    )
    with pytest.raises(InvalidInputError) as caught:
        counted_month(request, agreement, _rules(agreement), None)
    assert (caught.value.code, caught.value.field, caught.value.feature) == (
        "invalid_input",
        "PeriodFacts.events[1]",
        "base_salary",
    )
