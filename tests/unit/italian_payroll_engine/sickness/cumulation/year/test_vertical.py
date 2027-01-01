"""Agreed working days of a vertical or mixed part time (Commercio art. 89).

Hand oracle, 2026, national holidays left out:

- Monday, Wednesday and Friday: 52 weeks and one Thursday give 156 days,
  less Easter Monday (6 April), 1 May and Christmas (25 December): 153;
- months January to June on a five-day week: 129 weekdays, less 1 and 6
  January, 6 April, 1 May and 2 June: 124; on a six-day week 155 days
  from Monday to Saturday, less those five and 25 April, a Saturday: 149;
- no pattern: no agreed days; a range that ends before it starts: none.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.cumulation.year.vertical.rules import (
    agreed_days,
    vertical_beyond,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

_EIGHT, _OFF = Decimal(8), Decimal(0)
_FIRST, _LAST = date(2026, 1, 1), date(2026, 12, 31)


def _worker(
    pattern: WorkPattern | None, week_days: int | None = None
) -> SicknessWorker:
    holidays = bundled_repository().load_national_holidays()
    return SicknessWorker(work_pattern=pattern, holidays=holidays, week_days=week_days)


def test_a_six_month_vertical_pattern_scales_the_window_by_annual_hours() -> None:
    """Three-fifths weekly hours for half the year is 3/10 of full time."""
    episode = SicknessEpisode("winter", date(2026, 1, 5), date(2026, 1, 6))
    treatment = _treatment(episode, ())
    pattern = WorkPattern(months=frozenset(range(1, 7)))
    treatment = replace(
        treatment,
        rules=treatment.rules.model_copy(update={"vertical_window_proportional": True}),
        worker=replace(_worker(pattern), hours_share=Decimal("0.6")),
    )
    assert treatment.vertical_ratio == Decimal("0.3")


def test_weekday_only_vertical_hours_have_no_months_multiplier() -> None:
    """Three eight-hour days of five make 24/40, not half a year."""
    episode = SicknessEpisode("winter", date(2026, 1, 5), date(2026, 1, 6))
    treatment = _treatment(episode, ())
    treatment = replace(
        treatment,
        rules=treatment.rules.model_copy(update={"vertical_window_proportional": True}),
        worker=replace(treatment.worker, hours_share=Decimal("0.6")),
    )
    assert treatment.vertical_ratio == Decimal("0.6")


def test_the_weekday_hours_set_the_agreed_days() -> None:
    """Monday, Wednesday and Friday: 153 days, Easter Monday out."""
    pattern = WorkPattern(
        weekday_hours=(_EIGHT, _OFF, _EIGHT, _OFF, _EIGHT, _OFF, _OFF)
    )

    days = agreed_days(_worker(pattern), _FIRST, _LAST)

    assert len(days) == 153
    assert date(2026, 4, 6) not in days
    assert date(2026, 4, 8) in days
    assert date(2026, 4, 7) not in days


@pytest.mark.parametrize(("week_days", "expected"), [(5, 124), (None, 124), (6, 149)])
def test_the_months_take_the_full_time_week(
    week_days: int | None, expected: int
) -> None:
    """A pattern of months works the first days of the full-time week."""
    pattern = WorkPattern(months=frozenset(range(1, 7)))

    assert len(agreed_days(_worker(pattern, week_days), _FIRST, _LAST)) == expected


def test_no_pattern_or_an_empty_range_has_no_days() -> None:
    """Without a pattern or a range there is nothing to count."""
    pattern = WorkPattern(months=frozenset({1}))

    assert agreed_days(_worker(None), _FIRST, _LAST) == frozenset()
    assert agreed_days(_worker(pattern), _LAST, _FIRST) == frozenset()


def _treatment(
    episode: SicknessEpisode, earlier: tuple[SicknessEpisode, ...]
) -> YearTreatment:
    work_rules = load_ccnl("commercio-confcommercio").work_rules
    assert work_rules is not None
    rules = work_rules.sickness_rules
    assert rules is not None
    pattern = WorkPattern(
        weekday_hours=(_EIGHT, _OFF, _EIGHT, _OFF, _EIGHT, _OFF, _OFF)
    )
    return YearTreatment(
        rules, episode, earlier, _worker(pattern), lambda _: Decimal(1)
    )


@pytest.mark.parametrize(
    ("start", "day", "past"),
    [
        (date(2026, 7, 8), date(2026, 7, 8), True),
        (date(2026, 7, 8), date(2026, 7, 9), True),
        (date(2026, 7, 10), date(2026, 7, 10), False),
        (date(2026, 7, 10), date(2026, 7, 11), False),
        (date(2026, 7, 11), date(2026, 7, 11), False),
    ],
)
def test_the_year_is_the_365_days_that_end_on_the_day(
    start: date, day: date, *, past: bool
) -> None:
    """Art. 89: 152 agreed days in the 365, half of them 76.

    Three days in 365 are 157, less 15 August, 8 and 26 December, 6 April and
    1 May.  Sick from 9 July 2025 to 7 January 2026, the 76 agreed days: the
    8 July 2026 is the 77th; the 365 days to 10 July leave out 9 July 2025.
    Thursday and Saturday take the count of the agreed day before.
    """
    before = SicknessEpisode("before", date(2025, 7, 9), date(2026, 1, 7))
    treatment = _treatment(SicknessEpisode("july", start, day), (before,))

    assert vertical_beyond(treatment, day) is past


@pytest.mark.parametrize(
    ("known_from", "hired", "past"),
    [
        (None, None, False),
        (date(2025, 12, 29), None, False),
        (date(2025, 12, 30), None, True),
        (date(2025, 12, 30), date(2025, 7, 11), True),
        (date(2025, 12, 30), date(2025, 7, 12), False),
    ],
)
def test_the_days_not_known_count_as_sick(
    known_from: date | None, hired: date | None, *, past: bool
) -> None:
    """Six agreed days from 29 June 2026 and 70 before 29 December are the 76.

    The 365 days to 10 July 2026 begin on Friday 11 July 2025.
    """
    july = SicknessEpisode("july", date(2026, 6, 29), date(2026, 7, 10))
    treatment = _treatment(july, ())
    treatment = replace(treatment, worker=replace(treatment.worker, hired_on=hired))

    assert vertical_beyond(treatment, july.ended_on, known_from) is past


@pytest.mark.parametrize(("week_days", "past"), [(None, None), (5, None), (6, False)])
def test_hours_on_every_day_of_the_week_are_no_vertical_part_time(
    week_days: int | None, *, past: bool | None
) -> None:
    """Five days of a week of five keep the 180 days; five of six do not."""
    july = SicknessEpisode("july", date(2026, 7, 8), date(2026, 7, 10))
    treatment = _treatment(july, ())
    pattern = WorkPattern(weekday_hours=(Decimal(4),) * 5 + (_OFF,) * 2)
    treatment = replace(treatment, worker=_worker(pattern, week_days))

    assert vertical_beyond(treatment, july.ended_on) is past


def test_a_serious_illness_keeps_the_calendar_count() -> None:
    """Arts. 196-197: the aspettativa of a serious illness is not converted."""
    serious = SicknessEpisode(
        "serious", date(2026, 1, 5), date(2026, 1, 5), serious_illness=True
    )

    assert vertical_beyond(_treatment(serious, ()), serious.started_on) is None
