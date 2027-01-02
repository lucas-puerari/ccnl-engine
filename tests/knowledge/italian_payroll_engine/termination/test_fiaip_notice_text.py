"""Agenti immobiliari FIAIP art. 176 (2025 text, PDF pp. 102-103): the notice.

Calendar days from the 1st or the 16th, by level and service: up to five
completed years Q and I 60, II and III 30, IV and V 20, VI 15; over five and up
to ten 90, 45, 30, 20; over ten 120, 60, 45, 20.
"""

from __future__ import annotations

import pytest

from tests.knowledge.italian_payroll_engine.termination.builders import length

pytestmark = pytest.mark.census("agenti-immobiliari-fiaip")


@pytest.mark.parametrize(
    ("months", "days"),
    [
        (60, "60 60 30 30 20 20 15"),
        (61, "90 90 45 45 30 30 20"),
        (121, "120 120 60 60 45 45 20"),
    ],
    ids=["five-years", "over-five", "over-ten"],
)
def test_the_days_of_every_level(months: int, days: str) -> None:
    """Quadri and levels I to VI."""
    levels = ("Q", "I", "II", "III", "IV", "V", "VI")

    assert [length("agenti-immobiliari-fiaip", lv, months) for lv in levels] == [
        (0, int(d)) for d in days.split()
    ]
