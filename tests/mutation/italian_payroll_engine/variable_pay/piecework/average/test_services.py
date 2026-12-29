"""The average profit of each day away of a run."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import pytest

from italian_payroll_engine.events import OvertimeEvent, PieceworkEvent, SicknessEpisode
from italian_payroll_engine.inputs import Weekday, WeeklyHours, WorkPattern
from italian_payroll_engine.variable_pay.piecework.average.services import (
    piecework_by_day,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext

_FRI = date(2026, 3, 6)


def _ctx(
    *events: WorkEvent,
    average: str | None = "2",
    week: str | None = "40",
    span: tuple[date, date] | None = None,
    **facts: object,
) -> RunContext:
    supplements = SimpleNamespace(
        hourly_divisor_weekly_hours=None if week is None else Decimal(week)
    )
    competence = date(2026, 3, 31)
    return cast(
        "RunContext",
        SimpleNamespace(
            cp=SimpleNamespace(year=2026, month=3),
            proration=SimpleNamespace(span=span),
            request=SimpleNamespace(**{
                "piecework_hourly_average": None
                if average is None
                else Decimal(average),
                "events": events,
                "work_pattern": None,
                "full_time_week_days": None,
                "weekly_rest_day": Weekday.SUNDAY,
                "weekly_hours": None,
                "full_time_weekly_hours": None,
                **facts,
            }),
            contract=SimpleNamespace(
                tctx=SimpleNamespace(competence=competence),
                ccnl=SimpleNamespace(
                    work_rules=SimpleNamespace(time_supplements=supplements),
                    parameters=SimpleNamespace(
                        hourly_divisor=SimpleNamespace(
                            value_at={competence: Decimal(173)}.__getitem__
                        )
                    ),
                ),
            ),
        ),
    )


def _sick(first: int, last: int) -> SicknessEpisode:
    return SicknessEpisode("a", date(2026, 3, first), date(2026, 3, last))


def _held(ctx: RunContext) -> dict[int, Decimal]:
    return {day.day: value for day, value in piecework_by_day(ctx).items() if value}


def _hours(value: str) -> WeeklyHours:
    return WeeklyHours(Decimal(value))


@pytest.mark.parametrize("average", [None, "0"])
def test_nothing_without_an_average(average: str | None) -> None:
    """Unknown or none."""
    assert not piecework_by_day(_ctx(_sick(2, 6), average=average))


@pytest.mark.parametrize(
    ("facts", "held"),
    [
        ({}, dict.fromkeys((5, 6, 9), Decimal(16))),
        ({"week": "35"}, dict.fromkeys((5, 6, 9), Decimal(14))),
        ({"week": None}, dict.fromkeys((5, 6, 9), Decimal(16))),
        (
            {"full_time_week_days": 6, "full_time_weekly_hours": _hours("36")},
            dict.fromkeys((5, 6, 7, 9), Decimal(12)),
        ),
        (
            {"weekly_rest_day": Weekday.FRIDAY},
            dict.fromkeys((7, 8, 9), Decimal(16)),
        ),
        (
            {
                "weekly_hours": _hours("20"),
                "full_time_weekly_hours": _hours("40"),
            },
            dict.fromkeys((5, 6, 9), Decimal(8)),
        ),
        (
            {
                "weekly_hours": _hours("20"),
                "full_time_weekly_hours": _hours("40"),
                "work_pattern": WorkPattern(
                    weekday_hours=tuple(map(Decimal, (3, 0, 0, 8, 4, 5, 0)))
                ),
            },
            {5: Decimal(16), 6: Decimal(8), 7: Decimal(10), 9: Decimal(6)},
        ),
        (
            {"work_pattern": WorkPattern(months=frozenset({3}))},
            dict.fromkeys((5, 6, 9), Decimal(16)),
        ),
    ],
    ids=[
        "five-days",
        "week-of-the-divisor",
        "week-of-40",
        "six-days",
        "rest-on-friday",
        "part-time",
        "pattern",
        "pattern-of-months",
    ],
)
def test_the_hours_of_a_day(facts: dict[str, Any], held: dict[int, Decimal]) -> None:
    """Thursday 5 to Monday 9 March at 2 euro an hour."""
    assert _held(_ctx(_sick(5, 9), **facts)) == held


def test_the_days_of_other_months_are_left_out() -> None:
    """An illness of three months: the month of the run alone, 173 hours."""
    long = SicknessEpisode("a", date(2026, 2, 1), date(2026, 4, 30))
    held = piecework_by_day(_ctx(long))

    assert set(held) == {date(2026, 3, day) for day in range(1, 32)}
    assert round(sum(held.values()), 10) == Decimal(346)


def test_the_days_after_the_employment_take_no_hours() -> None:
    """Sick from the 2nd, the employment ends on the 27th: 160 hours of 176.

    With the 30th and the 31st the month would be away whole, 173.
    """
    span = (date(2026, 3, 1), date(2026, 3, 27))
    held = _held(_ctx(_sick(2, 31), span=span))

    assert sum(held.values()) == Decimal(320)


def test_the_days_before_the_hiring_take_no_hours() -> None:
    """Hired on Tuesday the 10th."""
    span = (date(2026, 3, 10), date(2026, 3, 31))

    assert set(_held(_ctx(_sick(9, 11), span=span))) == {10, 11}


def test_a_part_time_month_is_of_its_hours() -> None:
    """20 hours of 40: 86.5 hours, 173 euro."""
    facts: dict[str, Any] = {
        "weekly_hours": _hours("20"),
        "full_time_weekly_hours": _hours("40"),
    }
    held = piecework_by_day(_ctx(_sick(1, 31), **facts))

    assert round(sum(held.values()), 10) == Decimal(173)


def test_the_hours_worked_take_nothing() -> None:
    """170 hours stated as piecework, and overtime: the day away holds its 8."""
    work = PieceworkEvent(_FRI, Decimal(170), Decimal(9))
    overtime = OvertimeEvent(_FRI, Decimal(5))

    assert _held(_ctx(_sick(9, 9), work, overtime)) == {9: Decimal(16)}
