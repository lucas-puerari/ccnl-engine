"""2013 art. 137, PDF p. 96: a recall to arms takes the indemnity of the law."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import MilitaryRecallEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_a_month_of_recall_to_arms() -> None:
    """L. 653/1940, level 4 October 2026: the pay with its two twelfths.

    With two scatti of 21.13 the pay is EUR 1,511.14, which leaves; the
    indemnity is 1,511.14 x 14 / 12 = 1,763.00.
    """
    event = MilitaryRecallEvent(date(2026, 10, 1), date(2026, 10, 31))
    result = commercio_run(
        event,
        month=10,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
    )
    assert amounts(result, "2026-10-regular_evt0") == [
        Decimal("1511.14"),
        Decimal("1763.00"),
    ]
