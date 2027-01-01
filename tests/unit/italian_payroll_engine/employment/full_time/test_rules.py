"""The non-convivente full time is the 40 hours of the CCNL, unless stated.

CCNL lavoro domestico of 28 October 2025, art. 14 c. 1 lett. b): "8 ore
giornaliere [...] per un totale di 40 ore settimanali [...] per i lavoratori
non conviventi"; table C gives their minimum by the hour.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import cast

import pytest

from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.full_time.rules import (
    hours_changes,
    is_vertical,
    part_time_ratio,
    with_contract_full_time,
)
from italian_payroll_engine.inputs import (
    SharedWeeklyHours,
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId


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


@pytest.mark.parametrize("job", [40, 54])
def test_a_live_in_shared_job_supplies_its_own_week(job: int) -> None:
    """Domestic art. 8(4): divide a live-in month by the shared job's stated hours."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(1)),
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 31),
        ccnl_id="lavoro-domestico-convivente",
        level_code="B",
        weekly_hours=SharedWeeklyHours(Decimal(20), Decimal(job)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    found = with_contract_full_time(request, ctx.contract)

    assert found.full_time_weekly_hours == WeeklyHours(Decimal(job))
    assert found.weekly_hours == request.weekly_hours


@pytest.mark.parametrize(
    ("regime", "weekly", "expected"),
    [
        ("non-convivente", WeeklyHours(Decimal(20)), WeeklyHours(Decimal(40))),
        ("non-convivente", WeeklyHours(Decimal(40)), WeeklyHours(Decimal(40))),
        ("non-convivente", WeeklyHours(Decimal(41)), None),
        (
            "convivente-orario-ridotto",
            SharedWeeklyHours(Decimal(15), Decimal(30)),
            None,
        ),
    ],
)
def test_only_hourly_pay_defaults_to_the_divisor_week_within_its_limit(
    regime: str, weekly: WeeklyHours, expected: WeeklyHours | None
) -> None:
    """Art. 14: accept 40 hours inclusive; flat pay needs no full-time week."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(1)),
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 31),
        ccnl_id=f"lavoro-domestico-{regime}",
        level_code="B",
        weekly_hours=weekly,
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    found = with_contract_full_time(request, ctx.contract)

    assert found.full_time_weekly_hours == expected


def test_a_contract_without_work_rules_does_not_supply_a_divisor_week() -> None:
    """A CCNL with no work rules cannot supply the hour divisor's week."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(1)),
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 31),
        ccnl_id="lavoro-domestico-non-convivente",
        level_code="B",
        weekly_hours=WeeklyHours(Decimal(20)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())
    ccnl = ctx.contract.ccnl.model_copy(update={"work_rules": None})
    contract = replace(ctx.contract, ccnl=ccnl)

    assert with_contract_full_time(request, contract).full_time_weekly_hours is None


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
