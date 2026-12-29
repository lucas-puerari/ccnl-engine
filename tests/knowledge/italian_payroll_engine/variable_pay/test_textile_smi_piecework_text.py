"""SMI art. 88, signed 2022 PDF pp. 92-94: piecework guarantees.

Level 3 in March 2026 has an ERN of EUR 1,853.17. Its 4.13% monthly
minimum is EUR 76.535921, or EUR 76.54 for 173 hours; for 40 hours
it is EUR 17.6961667, or EUR 17.70. Forty hours at EUR 1.50 of
prior average profit guarantee EUR 60, rather than EUR 20 at the new
rate. An unfinished batch with EUR 30 profit already earned owes EUR 30.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import PieceworkEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("tessile-smi")
_DAY = date(2026, 3, 10)


def _piecework(hours: str, profit: str, *, average: str | None = None) -> PeriodResult:
    event = PieceworkEvent(
        _DAY,
        Decimal(hours),
        Decimal(profit),
        "average" if average is not None else None,
        average_profit=Decimal(average) if average is not None else None,
    )
    return regular_period(
        ccnl_id="tessile-smi", level_code="3", year=2026, month=3, events=(event,)
    )


def _amount(result: PeriodResult, kind: str) -> Decimal:
    return sum(
        (item.amount for item in result.pay_items if item.item_id.endswith(kind)),
        Decimal(0),
    )


@pytest.mark.parametrize(("hours", "expected"), [("173", "76.54"), ("40", "17.70")])
def test_the_minimum_of_piecework_and_paced_chain_work(
    hours: str, expected: str
) -> None:
    """The art. 88 minimum is 4.13% of the ERN for hours at the tariff."""
    assert _amount(_piecework(hours, "0"), "_piecework_minimum") == Decimal(expected)


def test_a_settled_tariff_loses_no_prior_earnings() -> None:
    """After 15 days of involuntary loss, 40 x 1.50 protects EUR 60."""
    result = _piecework("40", "20", average="1.50")
    assert _amount(result, "_piecework_average") == Decimal("40.00")
    assert _amount(result, "_piecework") == Decimal("20.00")


def test_the_unfinished_batch_is_paid_at_departure() -> None:
    """The worker states the EUR 30 already earned at departure."""
    result = _piecework("40", "30")
    assert _amount(result, "_piecework") == Decimal("30.00")
