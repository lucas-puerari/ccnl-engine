"""The diaria average in the paid absences of a whole run.

The hand figures are those of the text test of the clauses.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from tests.knowledge.italian_payroll_engine.variable_pay import (
    test_commercio_agreed_diaria_absences_text as text,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("commercio-confcommercio")


@pytest.mark.parametrize(
    ("event", "average", "lines", "growth"),
    list(text.CASES.values()),
    ids=list(text.CASES),
)
def test_an_absence_holds_half_of_the_average(
    event: WorkEvent, average: int, lines: dict[str, str], growth: str
) -> None:
    """The lines of the event and the growth of the gross."""
    text.test_an_absence_holds_half_of_the_average(event, average, lines, growth)


def test_two_absences_of_a_month_add_up() -> None:
    """47.62 of permits and 108.06 of leave: 155.68; the deduction stays."""
    text.test_two_absences_of_a_month_add_up(text._VIOLENCE, "155.68")


def test_the_permits_past_their_deadline() -> None:
    """22 x 2,217.04 / 168 = 290.33; the run asks the average when unstated."""
    text.test_the_permits_past_their_deadline(1000, "290.33")
    text.test_the_run_of_the_deadline_asks_the_average()


def test_an_hour_of_a_part_time_worker() -> None:
    """8 x 500 / 84 = 47.62."""
    grown = text.run_half_time(1000) - text.run_half_time(0)

    assert grown == Decimal("47.62")
