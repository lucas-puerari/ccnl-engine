"""The days of a part-timer counted with their hours, and the notice on them."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.absence.inputs import AbsenceEvent
from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.absence.part_time.hours.rules import (
    days_worked,
    hours_notices,
    own_week,
)
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.inputs import WorkPattern
from ccnl_engine.working_time.hourly.policies import HourlyTerms

_D = Decimal
_WEEK = tuple(_D(h) for h in (7, 6, 5, 0, 1, 0, 0))
_STATED = WorkPattern(weekday_hours=_WEEK)
_MONTHS = WorkPattern(months=frozenset({4}))
_HOURS, _TERME = "commercio-confcommercio", "aziende-termali-federterme"


def _terms(
    ccnl_id: str = _TERME,
    pattern: WorkPattern | None = None,
    *,
    part_time: bool = True,
    week_days: int | None = None,
) -> HourlyTerms:
    return HourlyTerms(
        ccnl=load_ccnl(ccnl_id),
        pattern=pattern,
        part_time=part_time,
        full_time_week_days=week_days,
    )


def _event(days: int | None = None) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 4, 8), _D(50), end_date=date(2026, 4, 28), working_days=days
    )


@pytest.mark.parametrize(
    ("terms", "expected"),
    [
        (_terms(pattern=_STATED), _WEEK),
        (_terms(pattern=_STATED, part_time=False), None),
        (_terms(pattern=_MONTHS), None),
        (_terms(), None),
    ],
)
def test_the_hours_stated_are_those_of_a_part_timer(
    terms: HourlyTerms, expected: tuple[Decimal, ...] | None
) -> None:
    """Months alone state no hours; a full time needs none."""
    assert own_week(terms) == expected


@pytest.mark.parametrize(
    ("terms", "hours", "expected"),
    [
        (_terms(pattern=_STATED), _D(4), _D("4.75")),
        (_terms(pattern=_STATED), _D(3), _D("6.333333")),
        (_terms(pattern=_STATED), None, 5),
        (_terms(), _D(4), 5),
        (_terms(week_days=6), _D(4), 6),
    ],
)
def test_a_week_in_days_of_the_worker(
    terms: HourlyTerms, hours: Decimal | None, expected: Decimal | int
) -> None:
    """7 + 6 + 5 + 1 are 19 hours; without them the weekdays the divisor counts."""
    week = tuple(date(2026, 4, n) for n in range(6, 13))
    assert days_worked(week, terms, DailyDivisorMethod.BY_22, hours) == expected


def test_the_notice_names_the_pattern_and_the_first_absence() -> None:
    """More than half of the pay goes, and the hours of a day are not known."""
    later = AbsenceEvent(date(2026, 4, 29), _D(4))

    found = hours_notices({2: _event(), 5: later}, _terms(), _D("50.01"), _D(100))

    assert found == {
        2: CalculationIssue(
            code="part_time_day_hours_taken_as_even",
            message=(
                "the absences from 2026-04-08 deduct more than half of the pay of a "
                "part-timer whose hours of each weekday are not stated: the days "
                "worked are taken as those of the full-time week, all of the same "
                "hours; state them in Employment.work_pattern "
                "(WorkPattern.weekday_hours)"
            ),
            status=CalculationStatus.PROVISIONAL,
            fact="work_pattern",
            capability="absence",
            blocks=False,
        )
    }


@pytest.mark.parametrize(
    ("terms", "days", "noticed"),
    [
        (_terms(), None, True),
        (_terms(), 15, True),
        (_terms(pattern=_MONTHS), None, True),
        (_terms(_HOURS), None, True),
        (_terms(_HOURS), 15, False),
        (_terms(pattern=_STATED), None, False),
        (_terms(part_time=False), None, False),
        (_terms("metalmeccanico-federmeccanica"), None, False),
    ],
)
def test_who_has_the_notice(
    terms: HourlyTerms, days: int | None, noticed: bool
) -> None:
    """Days deducted at a daily quota have their own; Metalmeccanico no rule."""
    found = hours_notices({0: _event(days)}, terms, _D(60), _D(100))
    assert bool(found) is noticed


def test_half_of_the_pay_needs_no_hours() -> None:
    """No limit is below it."""
    assert hours_notices({0: _event()}, _terms(), _D(50), _D(100)) == {}
