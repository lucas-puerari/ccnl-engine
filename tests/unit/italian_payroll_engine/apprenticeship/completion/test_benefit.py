"""The apprentice rates of the twelve months after the training (art. 47 c. 7).

Assofarm level 4, hired on 1 January 2023, 36 months of training: from
January 2026 the worker is paid at the qualified level and the contributions
keep the apprentice rates until December 2026 (INPS circ. 108/2018 par. 3.2-3.3).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.apprenticeship.completion.rules import (
    BENEFIT_HIRE_UNKNOWN,
    benefit_hire_issue,
    contribution_contract,
)
from italian_payroll_engine.employment.apprentice.rules import on_month
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_END = date(2025, 12, 31)


def _apprentice(hired: bool | None = False) -> Apprentice:
    return Apprentice(36, suspension_days=(), hired_on_unemployment_benefit=hired)


@pytest.mark.parametrize(
    ("end", "competence", "kept"),
    [
        (None, date(2026, 1, 1), False),
        (_END, date(2025, 12, 1), False),
        (_END, date(2026, 1, 1), True),
        (_END, date(2026, 12, 1), True),
        (_END, date(2027, 1, 1), False),
        (date(2026, 1, 14), date(2027, 1, 1), True),
        (date(2026, 1, 14), date(2027, 2, 1), False),
    ],
)
def test_the_window_runs_from_the_end_for_twelve_months(
    end: date | None, competence: date, kept: bool
) -> None:
    """A month after the end, starting within twelve months of it."""
    apprentice = _apprentice()
    found = contribution_contract(apprentice, end, competence)
    assert (found is not None) is kept


@pytest.mark.parametrize(
    ("months", "end", "competence", "last"),
    [
        (24, date(2026, 10, 31), date(2026, 11, 1), 23),
        (30, date(2026, 10, 31), date(2027, 5, 1), 23),
        (16, date(2026, 3, 15), date(2026, 9, 1), 10),
        (3, date(2026, 3, 15), date(2026, 9, 1), 0),
    ],
)
def test_retained_count_stops_in_the_last_training_month(
    months: int, end: date, competence: date, last: int
) -> None:
    """On EUR 1,570, 3% is 47.10 and 1.5% is 23.55, not 10% or 157.00."""
    apprentice = Apprentice(months, hired_on_unemployment_benefit=False)
    assert contribution_contract(apprentice, end, competence) == replace(
        apprentice, months_elapsed=last
    )
    excluded = replace(apprentice, hired_on_unemployment_benefit=True)
    assert contribution_contract(excluded, end, competence) is None


@pytest.mark.parametrize(("day", "june"), [(1, 12), (16, 11)])
def test_training_anniversaries_take_effect_at_the_start_of_competence(
    day: int, june: int
) -> None:
    """A 1 June anniversary counts in June; a 16 June anniversary counts in July."""
    hire = date(2025, 6, day)
    apprentice = Apprentice(0, months_as_of=hire)
    assert on_month(apprentice, 2026, 6, hire).months_elapsed == june
    assert on_month(apprentice, 2026, 7, hire).months_elapsed == june + 1


def test_the_hire_is_a_bool() -> None:
    """A non-bool hire is rejected."""
    with pytest.raises(InvalidInputError, match="hired_on_unemployment_benefit"):
        replace(_apprentice(), hired_on_unemployment_benefit="no")  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("kept", "asked"),
    [
        (None, False),
        (_apprentice(None), True),
        (_apprentice(False), False),
        (_apprentice(True), False),
    ],
    ids=["no-kept-rates", "unstated", "not-on-benefit", "on-benefit"],
)
def test_the_hire_on_benefit_is_asked_while_the_rates_are_kept(
    kept: Apprentice | None, asked: bool
) -> None:
    """Art. 47 c. 4 matters only to a run that keeps the apprentice rates."""
    ctx = cast("RunContext", SimpleNamespace(contribution_apprentice=kept))

    assert benefit_hire_issue(ctx) is (BENEFIT_HIRE_UNKNOWN if asked else None)
