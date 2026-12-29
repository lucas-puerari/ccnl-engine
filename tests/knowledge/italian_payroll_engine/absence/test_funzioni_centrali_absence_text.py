"""Comparto Funzioni Centrali: what an unpaid day, an hour and a strike take off.

CCNL 27.1.2025 art. 29 (PDF p. 46): "la corrispondente retribuzione mensile" over
156 an hour (c. 3) and over 30 a day (c. 4).  CCNL 12.2.2018 art. 81 c. 1 (p.
93): a strike shorter than a day takes off its hours, at the individual monthly
pay.  An Assistente has 1,834.56 a month in March 2026, all of it in that pay.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("funzioni-centrali-aran")

_DAY = date(2026, 3, 2)


@pytest.mark.parametrize(
    ("hours", "days", "reason", "off"),
    [
        ("7.2", 1, None, "61.15"),
        ("36", 5, None, "305.76"),
        ("2", None, None, "23.52"),
        ("2", None, "strike", "23.52"),
        ("7.2", None, None, "61.15"),
        ("7", None, "strike", "82.32"),
    ],
    ids=[
        "a-day",
        "a-week",
        "two-hours",
        "strike-of-two-hours",
        "a-day-in-hours",
        "strike-of-seven-hours",
    ],
)
def test_an_unpaid_absence_and_a_strike(
    hours: str, days: int | None, reason: str | None, off: str
) -> None:
    """1,834.56 / 30 is 61.15 a day, / 156 is 11.76 an hour.

    The hours of a date stop at the day, our reading; art. 81 prices each hour
    of a strike shorter than the day.
    """
    absence = AbsenceEvent(
        _DAY,
        Decimal(hours),
        end_date=None if days is None else _DAY + timedelta(days=days - 1),
        working_days=days,
        no_pay_due=False,
        suspends_accrual=False,
        reason=reason,
    )

    result = commercio_run(
        absence,
        ccnl_id="funzioni-centrali-aran",
        level_code="ASSISTENTI",
        category=WorkerCategory.IMPIEGATO,
        month=3,
    )

    (item,) = (i for i in result.pay_items if i.kind == "absence_deduction")
    assert item.amount == Decimal(off)
