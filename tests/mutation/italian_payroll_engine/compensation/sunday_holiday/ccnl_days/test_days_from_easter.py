"""The religious holidays a clause pays by its own list of days.

Easter is on 5 April 2026: the Ascension is 14 May and Corpus Domini 4 June, two
Thursdays.  29 June, the patron saint of Rome, is a holiday there and on the list
of Multiservizi art. 41 too: a Monday in 2026, paid once.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import Any, cast

import pytest

from italian_payroll_engine.compensation.sunday_holiday.ccnl_days.rules import (
    clause_days,
)
from italian_payroll_engine.inputs import Weekday, WorkerCategory
from tests.knowledge.italian_payroll_engine.multiservizi_cases import ANIP
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run


@pytest.mark.parametrize(
    ("code", "day"),
    [
        ("good_friday", date(2026, 4, 3)),
        ("ascension", date(2026, 5, 14)),
        ("corpus_domini", date(2026, 6, 4)),
        ("06-29", date(2026, 6, 29)),
    ],
)
def test_the_day_of_each_code(code: str, day: date) -> None:
    """The day is paid in its month to who rests on its weekday, and only then."""
    clause = cast("Any", SimpleNamespace(on_rest_day=True, on_saturday=False))

    def paid(month: int, rest: int) -> list[date]:
        request = SimpleNamespace(
            period_id=SimpleNamespace(year=2026, month=month),
            employment_period=None,
            weekly_rest_day=SimpleNamespace(number=rest),
            weekly_rest_days=None,
        )
        ctx = cast("Any", SimpleNamespace(request=request))
        return clause_days(ctx, clause, (code,))

    assert paid(day.month, day.weekday()) == [day]
    assert paid(day.month + 1, day.weekday()) == []
    assert paid(day.month, day.weekday() - 1) == []


@pytest.mark.parametrize("patron", ["06-29", "12-07"], ids=["rome", "milan"])
def test_29_june_is_paid_once(patron: str) -> None:
    """1,303.50 / 22 = 59.25, in Rome as elsewhere."""
    result = run(
        "regular",
        6,
        hired=date(2026, 1, 1),
        ccnl=ANIP,
        weekly_rest_day=Weekday.MONDAY,
        employment={
            "level_code": "2",
            "category": WorkerCategory.OPERAIO,
            "roles": frozenset(),
        },
        employer={"patron_saint_day": patron},
    )

    assert amount(result, "sunday_holiday_2026-06-regular") == Decimal("59.25")
