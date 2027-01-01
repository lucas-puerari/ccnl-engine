"""Direct calendar-month sickness protection and history notices."""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import cast

import pytest

from italian_payroll_engine.leave.accrual.sickness.months.rules import (
    SICKNESS_HISTORY,
    _whole_months,
    sick_month_adjustment,
    sick_month_notice,
)
from italian_payroll_engine.period.context.services import RunContext
from italian_payroll_engine.sickness.models import SicknessEpisode


def _context(
    month: int,
    episodes: tuple[SicknessEpisode, ...],
    *,
    known: bool = True,
    known_from: date | None = None,
    events: tuple[SicknessEpisode, ...] = (),
) -> RunContext:
    """Provide only the context facts read by the sickness rules.

    Returns:
        A typed stub of the run context.
    """
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                period_id=SimpleNamespace(year=2026, month=month), events=events
            ),
            opening=SimpleNamespace(
                accrual=SimpleNamespace(
                    sickness_episodes=episodes, sickness_known_from=known_from
                ),
                history_known=known,
            ),
            cp=SimpleNamespace(year=2026),
        ),
    )


def _episode(start: date, end: date, number: int = 1) -> SicknessEpisode:
    """Create a recorded illness interval.

    Returns:
        An episode covering both endpoints.
    """
    return SicknessEpisode(str(number), start, end)


@pytest.mark.parametrize(
    ("month", "expected_count", "adjustment"),
    [
        (6, 6, Decimal(0)),
        (7, 7, Decimal(-1)),
        (11, 11, Decimal(-1)),
        (12, 12, Decimal(-7)),
    ],
)
def test_full_month_boundaries(
    month: int, expected_count: int, adjustment: Decimal
) -> None:
    """Six months are protected and December recovers the first six."""
    ctx = _context(month, (_episode(date(2026, 1, 1), date(2026, 12, 31)),))
    assert _whole_months(ctx) == expected_count
    assert sick_month_adjustment(ctx) == adjustment


def test_a_month_one_day_short() -> None:
    """A gap of one day does not count the month or reduce its credit."""
    ctx = _context(7, (_episode(date(2026, 1, 1), date(2026, 7, 30)),))
    assert _whole_months(ctx) == 6
    assert sick_month_adjustment(ctx) == Decimal(0)


@pytest.mark.parametrize("second_start", [date(2026, 4, 30), date(2026, 5, 1)])
def test_episodes_join_without_double_counting(second_start: date) -> None:
    """Overlapping and adjacent episodes cover exactly seven calendar months."""
    first = _episode(date(2026, 1, 1), date(2026, 4, 30))
    second = _episode(second_start, date(2026, 7, 31), 2)
    ctx = _context(7, (first,), events=(second,))
    assert _whole_months(ctx) == 7
    assert sick_month_adjustment(ctx) == Decimal(-1)


@pytest.mark.parametrize(
    ("known", "start", "notice"),
    [
        (True, None, False),
        (True, date(2026, 1, 1), False),
        (True, date(2026, 1, 2), True),
        (False, None, True),
    ],
)
def test_notice_history(known: bool, start: date | None, notice: bool) -> None:
    """Only a complete known history suppresses the nonblocking issue."""
    issues = sick_month_notice(_context(7, (), known=known, known_from=start))
    assert len(issues) == int(notice)
    if notice:
        assert issues[0].code == SICKNESS_HISTORY
        assert issues[0].message == (
            "Earlier sickness history is unknown; only recorded whole months "
            "count toward the six-month ferie protection."
        )
        assert issues[0].capability == "leave"
        assert issues[0].blocks is False
