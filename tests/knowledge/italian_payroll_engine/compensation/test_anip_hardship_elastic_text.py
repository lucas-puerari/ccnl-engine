"""Multiservizi ANIP, hardship days and moved hours (Filcams copy of 2021).

- "Indennità lavoro disagiato" (PDF p. 43): for each day of cleaning with the
  bilancino, the bridge or the aerial ladder "una speciale indennità nella
  misura del 15% della retribuzione tabellare".  The day of the tabellare on a
  week of five is a 22nd, our reading: 779.21 x 15% / 22 = 5.31, 15.93 for
  three days.
- Art. 33 (p. 50): the hours moved under the elastic clause take "la
  maggiorazione del 10% della retribuzione oraria globale di fatto": 2 x 10% x
  1,303.50 / 173 = 1.51.

Level 2 operaio, March 2026.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.multiservizi_cases import (
    ANIP,
    HIRED,
    OPERAIO,
    event_pay,
    month,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult


@pytest.mark.census("multiservizi-anip")
def test_three_days_of_hardship_work() -> None:
    """Paid by the days the caller states for the role."""
    result: PeriodResult = run(
        "regular",
        3,
        ccnl=ANIP,
        hired=HIRED,
        employment={
            "level_code": "2",
            "category": OPERAIO,
            "roles": frozenset({"lavoro_disagiato"}),
            "full_time_week_days": 5,
        },
        facts={"presence_days": 3},
    )

    paid = [
        i.amount
        for i in result.pay_items
        if getattr(i, "allowance_code", None) == "HARDSHIP"
    ]
    assert paid == [Decimal("15.93")]


@pytest.mark.census("multiservizi-anip")
def test_two_moved_hours_of_a_part_time_worker() -> None:
    """The premium alone: the hours are already in the part-time pay."""
    moved = OvertimeEvent(
        HIRED.replace(month=3, day=12),
        Decimal(2),
        kind=OvertimeKind("elastica_collocazione"),
    )

    result = month(
        ANIP,
        3,
        "2",
        OPERAIO,
        moved,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    assert event_pay(result) == [Decimal("1.51")]
