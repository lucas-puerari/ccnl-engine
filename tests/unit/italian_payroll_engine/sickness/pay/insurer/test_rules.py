"""The INPS share of a sick segment and its part for the extra months."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.pay.insurer.rules import (
    CalendarAdvance,
    inps_share,
    ratei_of,
    rounding_of,
)
from italian_payroll_engine.sickness.term.rules import SicknessTerms

_SEGMENT = SickDaySegment(
    date(2026, 6, 4),
    date(2026, 6, 13),
    4,
    SickDayKind.INDEMNIFIED,
    Decimal("0.5"),
    Decimal(1),
)


@pytest.mark.parametrize(
    ("with_holidays", "base", "expected"),
    [(False, 70, 350), (False, None, 300), (True, 70, 70)],
    ids=["statutory-base", "contractual-base", "weekday-holiday"],
)
def test_the_share_is_of_the_base_known(
    with_holidays: bool, base: int | None, expected: int
) -> None:
    """Take half of 70 per covered day, or half of the CCNL's 600 without a base."""
    segment, terms = _SEGMENT, SicknessTerms()
    if with_holidays:
        # Only June 1 and 3 qualify for an operaio: June 2 is a national holiday.
        segment = replace(_SEGMENT, first=date(2026, 6, 1), last=date(2026, 6, 3))
        terms = SicknessTerms(
            category=WorkerCategory.OPERAIO, holidays=load_national_holidays()
        )

    daily = None if base is None else Decimal(base)
    assert inps_share(segment, Decimal(600), daily, terms) == Decimal(expected)


@pytest.mark.parametrize(
    ("base", "top_up", "ratei"),
    [("70", "1", "50"), ("70", "0", "0"), (None, "1", "0")],
    ids=["top-up", "no-top-up", "no-base"],
)
def test_the_ratei_follow_the_top_up(base: str | None, top_up: str, ratei: str) -> None:
    """A seventh of 350, only where the company tops the indemnity up."""
    daily = None if base is None else Decimal(base)
    seventh = Decimal(1) / 7

    part = ratei_of(_SEGMENT, daily, SicknessTerms(), Decimal(top_up), seventh)

    assert round(part, 10) == Decimal(ratei)


@pytest.mark.parametrize(
    ("first_units", "second_episode", "expected"),
    [(0, "first", "0.01"), (1, "first", "0"), (0, "second", "0")],
    ids=["calendar-only", "both-salary-bearing", "different-episodes"],
)
def test_rounding_carries_only_across_calendar_splits_of_the_same_episode(
    first_units: int, second_episode: str, expected: str
) -> None:
    """Two advances of 10.004 round to 20.01 together and to 20.00 separately."""
    first_day, second_day = date(2026, 6, 4), date(2026, 6, 5)
    first = replace(_SEGMENT, first=first_day, last=first_day)
    second = replace(_SEGMENT, first=second_day, last=second_day, first_index=5)
    advance, terms, daily = CalendarAdvance(), SicknessTerms(), Decimal("20.008")

    rounding_of(advance, "first", first, daily, terms, Decimal(first_units))

    assert rounding_of(advance, second_episode, second, daily, terms, Decimal(1)) == (
        Decimal(expected)
    )
