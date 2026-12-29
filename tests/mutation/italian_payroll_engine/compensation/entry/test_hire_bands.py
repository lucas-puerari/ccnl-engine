"""A hire within the wait of its cohort: the start in the level is not asked.

Vigilanza privata, 2023 renewal p. 2: 18 months at the fifth level, hires from
9 April 2013; an earlier hire keeps terms the clause does not give.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.models import TransitionHireBand
from italian_payroll_engine.compensation.entry.step.rules import (
    hired_within_wait,
    steps_on_months,
)

_MARCH = date(2026, 3, 1)


@pytest.mark.parametrize(
    ("hired", "within"),
    [
        (date(2026, 3, 1), True),
        (date(2024, 10, 1), True),
        (date(2024, 9, 1), False),
        (date(2013, 4, 9), False),
        (date(2013, 4, 8), False),
    ],
)
def test_the_guard_within_eighteen_months(hired: date, *, within: bool) -> None:
    """October 2024 to March 2026 is seventeen months; September eighteen."""
    level = load_ccnl("vigilanza-privata-assiv").level_by_code("5")
    assert hired_within_wait(level, hired, _MARCH) is within


def test_the_latest_band_sets_the_wait() -> None:
    """Twelve months for hires from 2025, eighteen before, none before 2013."""
    level = load_ccnl("vigilanza-privata-assiv").level_by_code("5")
    later = TransitionHireBand(hired_from=date(2025, 1, 1), after_months=12)
    for bands in (
        (later, *level.transition_hire_bands),
        (*level.transition_hire_bands, later),
    ):
        two = level.model_copy(update={"transition_hire_bands": bands})
        assert not hired_within_wait(two, date(2025, 1, 1), _MARCH)
        assert hired_within_wait(two, date(2024, 12, 1), _MARCH)
        assert not hired_within_wait(two, date(2012, 1, 1), date(2012, 2, 1))


def test_which_levels_step_after_plain_months_on_them() -> None:
    """One wait for every hire; not two waits, a service count or a cutoff."""
    level = load_ccnl("vigilanza-privata-assiv").level_by_code("5")
    assert steps_on_months(level)
    shorter = TransitionHireBand(hired_from=date(2025, 1, 1), after_months=12)
    bands = (*level.transition_hire_bands, shorter)
    for change in (
        {"transition_hire_bands": bands},
        {"transition_service_months": 18},
        {"transition_by": date(2026, 1, 1)},
        {"transition_to": None},
        {"transition_after_months": None},
    ):
        assert not steps_on_months(level.model_copy(update=change))
