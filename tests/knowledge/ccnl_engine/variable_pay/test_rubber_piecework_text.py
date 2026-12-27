"""Gomma plastica, signed base Art. 22 (PDF pp. 47-49), piecework.

At level I in 2026 the minimum is 1,614.73. Art. 22 adds 0.52 monthly
on top of its 8%: 129.6984, rounded to 129.70. Forty hours of a
173-hour month earn 129.6984 x 40 / 173 = 29.99.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from ccnl_engine.events import PieceworkEvent
from tests.knowledge.ccnl_engine.federmeccanica_cases import paid
from tests.knowledge.ccnl_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")

run = partial(
    _run, 9, ccnl="gomma-plastica-federazione-gomma-plastica", level="I",
    hired=date(2026, 1, 1), company_premium=True,
)
_DAY = date(2026, 9, 30)


def test_the_monthly_minimum_with_the_fixed_addition() -> None:
    """The tariff fails to pay the worker without fault: add EUR 129.70."""
    result = run(PieceworkEvent(_DAY, Decimal(173), Decimal(0)))

    assert paid(result, "_piecework_minimum") == Decimal("129.70")


def test_a_short_month_scales_the_addition() -> None:
    """The 0.52 is divided by 173 with the 8% of the minimo."""
    result = run(PieceworkEvent(_DAY, Decimal(40), Decimal(0)))

    assert paid(result, "_piecework_minimum") == Decimal("29.99")


@pytest.mark.parametrize(
    ("average", "least"), [("1.00", "36.00"), ("0.50", "29.99")]
)
def test_the_90_percent_of_the_quarter_before(average: str, least: str) -> None:
    """Art. 22 c. 17: 40 hours x 90% x 1.00 = 36; never under 29.99."""
    event = PieceworkEvent(
        _DAY, Decimal(40), Decimal(0), "settling", average_profit=Decimal(average)
    )

    assert paid(run(event), "_piecework_minimum") == Decimal(least)
