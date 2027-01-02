"""Poste signed 2024, Art. 41 pp. 111-112 and Art. 65 p. 141."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
from italian_payroll_engine.sickness.cumulation.vertical.rules import (
    with_vertical_limits,
)
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.models import SeriousIllnessKind, SicknessEpisode
from italian_payroll_engine.types import present
from tests.knowledge.italian_payroll_engine.support import regular_period
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_AGREEMENT = "poste-italiane-k700"
pytestmark = pytest.mark.census("poste-italiane-k700")


@pytest.mark.parametrize(
    ("day_number", "special", "due", "beyond"),
    [
        (1, False, 100, False),
        (502, False, 100, False),
        (503, False, 0, False),
        (609, False, 0, False),
        (610, False, 0, True),
        (503, True, 100, False),
        (730, True, 100, False),
        (731, True, 0, True),
    ],
)
def test_fixed_pay_and_retention_limits(
    day_number: int, special: bool, due: int, *, beyond: bool
) -> None:
    """At €100 daily fixed pay, one full-rate day costs €100, an unpaid day €0."""
    agreement = load_ccnl(_AGREEMENT)
    assert agreement.work_rules is not None
    rules = agreement.work_rules.sickness_rules
    assert rules is not None
    assert rules.cumulation is not None
    start = date(2025, 1, 1)
    today = start + timedelta(days=day_number - 1)
    kind = SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY if special else None
    episode = SicknessEpisode("current", start, today, serious_illness_kind=kind)
    treatment = CumulativeTreatment(rules, rules.cumulation, episode, ())
    result = treatment.day(day_number, today)
    assert result.rate * Decimal(100) == Decimal(due)
    assert result.beyond_comporto is beyond


def test_hourly_fixed_pay_quota() -> None:
    """Art. 65 III: (€1,381.56 + €524.86) / 156 = €12.22."""
    result = regular_period(
        ccnl_id=_AGREEMENT,
        level_code="C",
        month=7,
        events=(AbsenceEvent(date(2026, 7, 7), Decimal(1)),),
    )
    assert result.unpaid_absence_deduction == Decimal("12.22")


@pytest.mark.parametrize(
    ("care_days", "beyond"), [(0, True), (30, False)], ids=["no-care", "thirty-days"]
)
def test_days_of_care_are_out_of_the_limit(care_days: int, *, beyond: bool) -> None:
    """Note to art. 41, pp. 114-115: thirty days a year "non si computano".

    Day 630 of an illness is past 609; less 30 days of care it is the 600th.
    """
    agreement = load_ccnl(_AGREEMENT)
    assert agreement.work_rules is not None
    rules = agreement.work_rules.sickness_rules
    assert rules is not None
    assert rules.cumulation is not None
    start = date(2025, 1, 1)
    today = start + timedelta(days=629)
    care = tuple(start + timedelta(days=i) for i in range(care_days))
    episode = SicknessEpisode("s", start, today, excluded_comporto_days=care)
    treatment = CumulativeTreatment(rules, rules.cumulation, episode, ())
    assert treatment.day(630, today).beyond_comporto is beyond


def test_a_month_of_care_is_paid_as_sickness() -> None:
    """Note to art. 41: "il regime delle assenze per malattia", the whole pay."""
    first = date(2026, 9, 1)
    days = tuple(first + timedelta(days=i) for i in range(30))
    episode = SicknessEpisode("s", first, days[-1], excluded_comporto_days=days)
    result = regular_period(
        ccnl_id=_AGREEMENT, level_code="C", month=9, events=(episode,)
    )
    assert result.paid_gross == Decimal("1957.42")


def _long_illness(month: int, *day_hours: str) -> Decimal:
    """Pay a month of 2026 ill since 4 October 2025.

    Returns:
        The gross pay of the month.
    """
    hours = (*map(Decimal, day_hours), Decimal(0), Decimal(0))
    last = date(2026, month + 1, 1) - timedelta(days=1)
    return run(
        "regular",
        month,
        hired=date(2020, 1, 1),
        ccnl=_AGREEMENT,
        events=(SicknessEpisode("s", date(2025, 10, 4), last),),
        employment={
            "level_code": "C",
            "weekly_hours": WeeklyHours(sum(hours, Decimal(0))),
            "full_time_weekly_hours": WeeklyHours(Decimal(36)),
            "full_time_week_days": 5,
            "work_pattern": WorkPattern(weekday_hours=hours),
        },
    ).paid_gross


@pytest.mark.parametrize(
    ("month", "day_hours", "due"),
    [
        (7, ("7.2", "7.2", "7.2", "0", "0"), "1143.86"),
        (8, ("7.2", "7.2", "7.2", "0", "0"), "0"),
        (8, ("6", "6", "6", "3.6", "0"), "1143.86"),
        (8, ("4.32", "4.32", "4.32", "4.32", "4.32"), "1143.86"),
    ],
    ids=["day-301", "past-301", "four-days", "every-day"],
)
def test_the_limits_follow_the_days_of_a_part_time_worker(
    month: int, day_hours: tuple[str, ...], due: str
) -> None:
    """Art. 23 c. XIII, p. 68: "in relazione alle giornate di prestazione".

    Three days of five: 502 x 3 / 5 = 301 days at the whole pay, the last 31
    July 2026, and 609 x 3 / 5 = 365 of retention.  The same 21.6 hours on
    four days keep 401 days, on five all the 502.  Each element at 60%,
    828.94 + 314.92 = 1,143.86 a month.
    """
    assert _long_illness(month, *day_hours) == Decimal(due)


@pytest.mark.parametrize(
    ("day_number", "beyond"), [(365, False), (366, True)], ids=["last-day", "past"]
)
def test_the_job_of_a_part_time_worker_is_kept_in_proportion(
    day_number: int, *, beyond: bool
) -> None:
    """Art. 23 c. XIII: 609 x 3 / 5 = 365 days."""
    rules = present(present(load_ccnl(_AGREEMENT).work_rules).sickness_rules)
    hours = (Decimal("7.2"),) * 3 + (Decimal(0),) * 4
    worker = SicknessWorker(week_days=5, work_pattern=WorkPattern(hours))
    cumulation = with_vertical_limits(present(rules.cumulation), worker)
    start = date(2025, 1, 1)
    today = start + timedelta(days=day_number - 1)
    episode = SicknessEpisode("s", start, today)
    treatment = CumulativeTreatment(rules, cumulation, episode, (), worker)
    assert treatment.day(day_number, today).beyond_comporto is beyond
