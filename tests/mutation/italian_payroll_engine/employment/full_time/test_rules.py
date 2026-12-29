"""The non-convivente full time is the 40 hours of the CCNL, unless stated.

CCNL lavoro domestico of 28 October 2025, art. 14 c. 1 lett. b): "8 ore
giornaliere [...] per un totale di 40 ore settimanali [...] per i lavoratori
non conviventi"; table C gives their minimum by the hour.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employment.full_time.rules import (
    hours_changes,
    is_vertical,
    part_time_ratio,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    Permanent,
    SharedWeeklyHours,
    WeeklyHours,
    WorkPattern,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_ENGINE = PayrollEngine.bundled()


def _march(
    ccnl: str, weekly: int, full_time: int | None, job: int | None = None
) -> PeriodResult:
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 31),
            employment=Employment(
                ccnl_id=ccnl,
                level_code="B",
                seniority=new_hire(),
                weekly_hours=(
                    WeeklyHours(Decimal(weekly))
                    if job is None
                    else SharedWeeklyHours(Decimal(weekly), Decimal(job))
                ),
                full_time_weekly_hours=(
                    None if full_time is None else WeeklyHours(Decimal(full_time))
                ),
                roles=frozenset(),
                contract_type=Permanent(),
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            facts=PeriodFacts(
                contributable_hours=ContributableHours(Decimal(weekly * 52) / 12)
            ),
        )
    )


def _missing(result: PeriodResult) -> set[str]:
    return {b.detail for b in result.blockers if b.code == "missing_fact"}


def test_twenty_hours_are_paid_as_twenty_of_forty() -> None:
    """The 40-hour minimum 1215.07 x 20 / 40 = 607.54, as with 40 hours stated."""
    derived = _march("lavoro-domestico-non-convivente", 20, None)
    stated = _march("lavoro-domestico-non-convivente", 20, 40)

    assert derived.period_gross == stated.period_gross == Decimal("607.54")
    assert derived.period_net == stated.period_net
    assert "full_time_weekly_hours" not in _missing(derived)


def test_a_stated_full_time_is_kept() -> None:
    """A household that states 30 hours of full time pays 20 of 30: 810.05."""
    result = _march("lavoro-domestico-non-convivente", 20, 30)

    assert result.period_gross == Decimal("810.05")


@pytest.mark.parametrize(
    ("ccnl", "weekly", "job", "full", "gross"),
    [
        ("lavoro-domestico-convivente", 30, 54, None, "546.20"),
        ("lavoro-domestico-convivente", 20, 40, None, "491.58"),
        ("lavoro-domestico-convivente", 20, 40, 50, "393.26"),
        ("lavoro-domestico-non-convivente", 20, 30, None, "607.54"),
        ("lavoro-domestico-convivente-orario-ridotto", 15, 30, None, "351.13"),
    ],
)
def test_a_shared_job_is_the_full_time_of_a_monthly_pay(
    ccnl: str, weekly: int, job: int, full: int | None, gross: str
) -> None:
    """Art. 8 c. 4: 983.16 x 30 / 54 = 546.20, 983.16 x 20 / 40 = 491.58.

    A stated full time is kept, 983.16 x 20 / 50 = 393.26; the hourly table
    pays 20 of its 40 hours and the reduced week shares its pay on its own.
    """
    result = _march(ccnl, weekly, full, job)

    assert result.period_gross == Decimal(gross)
    assert "full_time_weekly_hours" not in _missing(result)


@pytest.mark.parametrize(
    ("ccnl", "weekly"),
    [
        ("lavoro-domestico-non-convivente", 45),
        ("lavoro-domestico-convivente", 40),
    ],
)
def test_the_fact_stays_missing_where_the_ccnl_week_does_not_decide(
    ccnl: str, weekly: int
) -> None:
    """Hours past the 40 of the CCNL; a convivente, whose table is monthly."""
    assert "full_time_weekly_hours" in _missing(_march(ccnl, weekly, None))


@pytest.mark.parametrize(
    ("weekly", "full", "ratio"),
    [(20, 40, Decimal("0.5")), (None, 40, None), (20, None, None), (40, 40, None)],
)
def test_the_part_time_ratio(
    weekly: int | None, full: int | None, ratio: Decimal | None
) -> None:
    """Weekly over full-time hours, only below one and with both stated."""
    request = SimpleNamespace(
        weekly_hours=None if weekly is None else SimpleNamespace(value=weekly),
        full_time_weekly_hours=None if full is None else SimpleNamespace(value=full),
    )

    assert part_time_ratio(cast("PeriodCalculationRequest", request)) == ratio


def _week(*hours: int) -> WorkPattern:
    return WorkPattern(weekday_hours=tuple(Decimal(h) for h in hours))


@pytest.mark.parametrize(
    ("pattern", "week_days", "vertical"),
    [
        (None, None, False),
        (_week(4, 4, 4, 4, 4, 0, 0), None, False),
        (_week(4, 4, 4, 4, 4, 0, 0), 5, False),
        (_week(4, 4, 4, 4, 4, 0, 0), 6, True),
        (_week(4, 4, 4, 4, 4, 4, 0), 6, False),
        (_week(4, 4, 4, 4, 4, 4, 0), 5, False),
        (_week(0, 5, 5, 5, 5, 4, 0), None, False),
        (_week(8, 8, 4, 4, 0, 0, 0), None, True),
        (WorkPattern(months=frozenset({1, 2})), None, True),
        (
            WorkPattern(_week(4, 4, 4, 4, 4, 0, 0).weekday_hours, frozenset({1, 2})),
            None,
            True,
        ),
    ],
)
def test_fewer_days_or_months_are_a_vertical_part_time(
    pattern: WorkPattern | None, week_days: int | None, *, vertical: bool
) -> None:
    """Hours on all the days of the full-time week, five unless stated, are not."""
    assert is_vertical(pattern, week_days) is vertical


def _from(day: int, hours: int | None, level: str = "4") -> MonthSegment:
    weekly = None if hours is None else WeeklyHours(Decimal(hours))
    return MonthSegment(date(2026, 4, day), level, weekly)


@pytest.mark.parametrize(
    ("segments", "expected"),
    [
        ((), ()),
        ((_from(1, 20), _from(16, 20, "3")), ()),
        ((_from(1, None), _from(16, 40)), ()),
        ((_from(1, 20), _from(16, None)), ((1, "0.5"), (16, "1"))),
        ((_from(1, 40), _from(16, 10)), ((1, "1"), (16, "0.25"))),
        (
            (_from(1, 20), _from(10, 20, "3"), _from(16, 30), _from(20, 20)),
            ((1, "0.5"), (16, "0.75"), (20, "0.5")),
        ),
    ],
)
def test_the_days_the_hours_change_on(
    segments: tuple[MonthSegment, ...], expected: tuple[tuple[int, str], ...]
) -> None:
    """Another level at the same hours is no change; no hours are full time."""
    request = SimpleNamespace(
        month_segments=segments, full_time_weekly_hours=WeeklyHours(Decimal(40))
    )
    days = tuple((date(2026, 4, day), Decimal(share)) for day, share in expected)

    assert hours_changes(cast("PeriodCalculationRequest", request)) == days
