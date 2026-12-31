"""Direct checks of calendar-hour proration and working-day boundaries."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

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
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import AbsenceEvent, LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.mutation.italian_payroll_engine.sickness.test_handlers import _req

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
            work_pattern=WorkPattern((Decimal(6),) * 5 + (Decimal(0),) * 2),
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
        # Three weekdays at 6 hours minus two unpaid hours; Easter Monday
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
            Decimal(138),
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
