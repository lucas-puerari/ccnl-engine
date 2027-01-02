"""Commercio art. 233: the board of a live-in worker.

2026 text, PDF p. 237: "In caso di carenza di norme locali" board and lodging
are worth "metà della retribuzione di fatto di cui all'art. 212", two meals
"un terzo", one meal "un quarto", the lodging "un quinto".  Level 4 hired in
2025 with no provincial element, so with the national terzo elemento of art.
219: 1,257.46 + 524.22 + 2.07 = 1,783.75 a month: 891.88, 594.58, 445.94 and
356.75.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import BoardTakenEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("commercio-confcommercio")

_PERIOD = EmploymentPeriod(date(2025, 1, 1), None)


@pytest.mark.parametrize(
    ("board", "value"),
    [
        ("board_and_lodging", "891.88"),
        ("two_meals", "594.58"),
        ("one_meal", "445.94"),
        ("lodging", "356.75"),
    ],
)
def test_the_shares_of_art_233(board: str, value: str) -> None:
    """Paid by the worker, the value comes off the net pay alone."""
    event = BoardTakenEvent(date(2026, 3, 1), live_in=board, live_in_charged=True)
    employer = EmployerProfile(headcount=Headcount(20), provincial_pay_element=False)
    plain = commercio_run(employer=employer, employment_period=_PERIOD)
    housed = commercio_run(event, employer=employer, employment_period=_PERIOD)

    assert plain.period_net - housed.period_net == Decimal(value)
    assert housed.contribution_breakdown == plain.contribution_breakdown
