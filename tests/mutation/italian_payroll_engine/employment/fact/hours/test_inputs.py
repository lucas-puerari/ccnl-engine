"""Hours at other levels: each level once, within the hours of the month."""

from __future__ import annotations

from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.employment.fact.hours.inputs import (
    ContributableHours,
    LevelHours,
)
from tests.mutation.italian_payroll_engine.refusals import assert_refused

_PATH = "ContributableHours.at_levels"


@pytest.mark.parametrize(
    ("at_levels", "reason"),
    [
        (
            (LevelHours("3", Decimal(1)), LevelHours("3", Decimal(2))),
            "must hold each level once",
        ),
        ((LevelHours("3", Decimal(11)),), "must not exceed value 10"),
    ],
)
def test_hours_at_other_levels_that_cannot_be_are_refused(
    at_levels: tuple[LevelHours, ...], reason: str
) -> None:
    """The error names the field of the levels."""
    assert_refused(
        partial(ContributableHours, Decimal(10), at_levels=at_levels),
        f"{_PATH} {reason}",
        _PATH,
        "employment_facts",
    )


def test_every_hour_may_be_worked_at_another_level() -> None:
    """Nothing is left at the level of the employment."""
    hours = ContributableHours(Decimal(10), at_levels=(LevelHours("3", Decimal(10)),))

    assert hours.own == 0
