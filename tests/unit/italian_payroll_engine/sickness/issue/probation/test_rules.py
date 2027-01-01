"""Direct checks of the probation month boundaries and recorded extensions."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.issue.probation.rules import (
    Probation,
    _last_day,
    probation_at,
    within_longest,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

_HIRED = date(2026, 1, 10)


@pytest.mark.parametrize(
    ("day", "within"), [(date(2028, 2, 28), True), (date(2028, 2, 29), False)]
)
def test_six_months_clip_to_leap_february(day: date, *, within: bool) -> None:
    """Six months after 31 August is 29 February in a leap year."""
    assert within_longest(date(2027, 8, 31), day) is within


@pytest.mark.parametrize(
    ("day", "limit", "expected"),
    [
        (date(2026, 7, 12), None, date(2026, 7, 13)),
        (date(2026, 7, 20), None, date(2026, 7, 14)),
        (date(2026, 7, 20), date(2026, 4, 1), date(2026, 4, 1)),
    ],
)
def test_only_unique_prior_days_inside_probation_extend_it(
    day: date, limit: date | None, expected: date
) -> None:
    """Jan 10 and Jul 9-12 extend once each; neither pre-hire nor Jul 18 counts."""
    episodes = (
        SicknessEpisode("late", date(2026, 7, 18), date(2026, 7, 18)),
        SicknessEpisode("cross", date(2026, 7, 10), date(2026, 7, 12)),
        SicknessEpisode("first", date(2026, 1, 8), _HIRED),
        SicknessEpisode("edge", date(2026, 7, 9), date(2026, 7, 11)),
    )
    assert _last_day(_HIRED, day, iter(episodes), limit) == expected


@pytest.mark.parametrize(
    ("hired", "hours", "day", "limit", "expected"),
    [
        (None, Decimal(40), date(2027, 2, 1), None, Probation.POSSIBLE),
        (_HIRED, Decimal(3), date(2027, 2, 1), None, Probation.POSSIBLE),
        (_HIRED, Decimal("3.01"), date(2027, 2, 1), None, Probation.OVER),
        (_HIRED, None, date(2026, 7, 9), None, Probation.POSSIBLE),
        (_HIRED, None, date(2026, 7, 10), None, Probation.IF_EXTENDED),
        (_HIRED, None, date(2027, 1, 9), None, Probation.IF_EXTENDED),
        (_HIRED, None, date(2027, 1, 10), None, Probation.OVER),
        (_HIRED, None, date(2026, 3, 31), date(2026, 4, 1), Probation.POSSIBLE),
        (_HIRED, None, date(2026, 4, 1), date(2026, 4, 1), Probation.IF_EXTENDED),
    ],
)
def test_notice_horizon_and_decree_scope(
    hired: date | None,
    hours: Decimal | None,
    day: date,
    limit: date | None,
    expected: Probation,
) -> None:
    """No hire or up to three hours/week leaves probation possible."""
    worker = SicknessWorker(
        hired_on=hired, weekly_hours=hours, probation_limit_on=limit
    )
    assert probation_at(worker, day, ()) is expected


def test_known_sickness_changes_the_classification() -> None:
    """Absence on the ordinary last day, July 9, extends it to July 10."""
    worker = SicknessWorker(hired_on=_HIRED)
    last = date(2026, 7, 9)
    earlier = SicknessEpisode("single", last, last)
    assert probation_at(worker, date(2026, 7, 10), (earlier,)) is Probation.POSSIBLE
