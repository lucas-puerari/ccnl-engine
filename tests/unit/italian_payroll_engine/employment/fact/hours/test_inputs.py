"""Hours at other levels: each level once, within the hours of the month."""

from __future__ import annotations

from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING, Any, cast

import pytest

from italian_payroll_engine.employment.fact.hours.inputs import (
    ContributableHours,
    LevelHours,
)
from tests.unit.italian_payroll_engine.refusals import assert_refused

if TYPE_CHECKING:
    from collections.abc import Callable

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


@pytest.mark.parametrize(
    ("build", "message", "field"),
    [
        (
            partial(ContributableHours, cast("Any", -1)),
            "ContributableHours.value must be a finite Decimal >= 0; got -1",
            "ContributableHours.value",
        ),
        (
            partial(ContributableHours, Decimal(1), services=cast("Any", None)),
            "ContributableHours.services must be a tuple or a list; got None",
            "ContributableHours.services",
        ),
        (
            partial(ContributableHours, Decimal(1), services=(Decimal(0),)),
            (
                "ContributableHours.services[0] must be a finite Decimal > 0; "
                "got Decimal('0')"
            ),
            "ContributableHours.services[0]",
        ),
        (
            partial(ContributableHours, Decimal(2), services=(Decimal(1),)),
            "ContributableHours.services must sum to value 2, got 1",
            "ContributableHours.services",
        ),
        (
            partial(ContributableHours, Decimal(1), at_levels=cast("Any", None)),
            "ContributableHours.at_levels must be a tuple or a list; got None",
            "ContributableHours.at_levels",
        ),
        (
            partial(ContributableHours, Decimal(1), at_levels=cast("Any", (None,))),
            "ContributableHours.at_levels[0] must be a LevelHours; got None",
            "ContributableHours.at_levels[0]",
        ),
        (
            partial(LevelHours, cast("Any", None), Decimal(1)),
            "LevelHours.level_code must be a str; got None",
            "LevelHours.level_code",
        ),
        (
            partial(LevelHours, "3", Decimal(0)),
            "LevelHours.hours must be a finite Decimal > 0; got Decimal('0')",
            "LevelHours.hours",
        ),
    ],
)
def test_invalid_hours_report_the_field_and_feature(
    build: Callable[[], object], message: str, field: str
) -> None:
    """Invalid hours identify the rejected field and employment facts feature."""
    assert_refused(build, message, field, "employment_facts")


def test_every_hour_may_be_worked_at_another_level() -> None:
    """Nothing is left at the level of the employment."""
    hours = ContributableHours(Decimal(10), at_levels=(LevelHours("3", Decimal(10)),))

    assert hours.own == 0
