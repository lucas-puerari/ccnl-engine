"""Acconciatura: the supplementary hours and the flexible weeks.

Renewal of 8 September 2014, PDF pages.

- Art. 19 lett. c (p. 5): "Tale lavoro supplementare, verrà compensato, salvo
  condizioni di miglior favore, con la maggiorazione forfettaria del 20%".
- Art. 17 (p. 16): "Per le ore prestate oltre l'orario contrattuale verrà corrisposta
  la maggiorazione del 10% da liquidare nei periodi di superamento dei medesimi", the
  hours being rested and the month unchanged.

Level 3 in March 2026, hired in January 2020: 1,495.25 / 173 = 8.643064 an hour.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import OvertimeEvent, OvertimeKind
from ccnl_engine.inputs import WeeklyHours, WorkerCategory
from tests.knowledge.ccnl_engine.employment.builders import amounts, commercio_run

pytestmark = pytest.mark.census("acconciatura-estetica-confartigianato")

_ID = "acconciatura-estetica-confartigianato"
_DAY = date(2026, 3, 12)


def test_four_supplementary_hours() -> None:
    """4 x 8.643064 x 1.20 = 41.49 to a worker on twenty hours a week."""
    hours = OvertimeEvent(_DAY, Decimal(4), kind=OvertimeKind.SUPPLEMENTARY)
    result = commercio_run(
        hours,
        ccnl_id=_ID,
        level_code="3",
        category=WorkerCategory.OPERAIO,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    assert amounts(result, "2026-03-regular_evt0") == [Decimal("41.49")]


def test_eight_hours_of_a_flexible_week() -> None:
    """8 x 8.643064 x 10% = 6.91, the premium alone."""
    hours = OvertimeEvent(_DAY, Decimal(8), kind=OvertimeKind.MULTIWEEK)
    result = commercio_run(
        hours, ccnl_id=_ID, level_code="3", category=WorkerCategory.OPERAIO
    )

    assert amounts(result, "2026-03-regular_evt0") == [Decimal("6.91")]
    assert result.period_gross == Decimal("1502.16")
