"""Service anniversaries that fall within a freeze.

The service of each case is counted from the 15th of a month, so a month of
service completes on a 15th.  A freeze holds its first day and not the day it
ends on.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.seniority.freeze.models import SeniorityFreeze
from italian_payroll_engine.seniority.freeze.rules import matured_without_freeze
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource


def _freeze(first: date, stop: date) -> SeniorityFreeze:
    return SeniorityFreeze(valid_from=first, valid_until=stop)


def _fact(as_of: date) -> SeniorityFact:
    return SeniorityFact(0, as_of, SenioritySource.EMPLOYER_RECORDS)


@pytest.mark.parametrize(
    ("first", "stop", "counted"),
    [
        (date(2020, 4, 15), date(2020, 6, 16), 9),
        (date(2020, 4, 16), date(2020, 6, 15), 11),
    ],
    ids=["both-anniversaries-inside", "both-anniversaries-outside"],
)
def test_the_first_day_is_frozen_and_the_end_day_is_not(
    first: date, stop: date, counted: int
) -> None:
    """April, May and June of the 12 are lost, or May alone."""
    found = matured_without_freeze(
        12, (_freeze(first, stop),), _fact(date(2020, 1, 15)), date(2021, 1, 15)
    )

    assert found == counted


def test_a_clock_set_on_the_first_frozen_day_resumes_at_the_end() -> None:
    """From 15 March, 10 months complete by 15 January and not 12."""
    freeze = _freeze(date(2020, 1, 15), date(2020, 3, 15))

    found = matured_without_freeze(
        12, (freeze,), _fact(date(2020, 1, 15)), date(2021, 1, 15)
    )

    assert found == 10


@pytest.mark.parametrize(
    ("freezes", "as_of", "counted"),
    [
        (
            (
                _freeze(date(2020, 1, 1), date(2020, 4, 15)),
                _freeze(date(2020, 6, 1), date(2020, 8, 1)),
            ),
            date(2020, 2, 15),
            8,
        ),
        (
            (
                _freeze(date(2019, 1, 1), date(2019, 6, 1)),
                _freeze(date(2020, 3, 1), date(2020, 5, 1)),
            ),
            date(2020, 1, 15),
            10,
        ),
        (
            (
                _freeze(date(2020, 6, 1), date(2020, 8, 1)),
                _freeze(date.min, date(2020, 4, 15)),
            ),
            date(2020, 2, 15),
            8,
        ),
    ],
    ids=["clock-inside-the-first", "first-already-over", "level-start-listed-last"],
)
def test_two_freezes_each_take_their_own_months(
    freezes: tuple[SeniorityFreeze, ...], as_of: date, counted: int
) -> None:
    """Of 12 months to 15 February 2021 (15 January for the second case).

    A clock inside the first freeze loses 2 to it and 2 to June and July; one
    over before the clock takes nothing, March and April two; the start of the
    level, listed after the CCNL freeze as ``freezes_at`` does, adds its 2.
    """
    through = as_of.replace(year=2021)

    assert matured_without_freeze(12, freezes, _fact(as_of), through) == counted


def test_a_cutoff_inside_the_freeze_of_a_new_clock_counts_nothing() -> None:
    """Zero stated months on 1 February, three aged to May, all frozen."""
    freeze = _freeze(date(2020, 1, 1), date(2020, 12, 1))

    found = matured_without_freeze(
        3, (freeze,), _fact(date(2020, 2, 1)), date(2020, 5, 1)
    )

    assert found == 0


@pytest.mark.parametrize(
    ("first", "stop", "counted"),
    [
        (date(2020, 4, 1), date(2020, 6, 1), 10),
        (date(2020, 4, 20), date(2020, 6, 10), 10),
    ],
    ids=["on-the-first", "mid-month"],
)
def test_the_calendar_clock_freezes_whole_months(
    first: date, stop: date, counted: int
) -> None:
    """April and May are lost and June counts, whatever the days."""
    found = matured_without_freeze(
        12,
        (_freeze(first, stop),),
        _fact(date(2020, 1, 1)),
        date(2021, 1, 1),
        same_month=True,
    )

    assert found == counted
