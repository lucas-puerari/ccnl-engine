"""SMI arts. 48-49, signed 2022 PDF p. 69: travel and transfer pay.

Level 3 in March 2026 has an ERN of EUR 1,853.17. Four travel hours
outside the ordinary hours earn 4 x 1,853.17 / 173 = EUR 42.85.
A transfer earns half a month, EUR 926.59, or a full EUR 1,853.17
when dependent family lives with the worker and follows them.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.pay_item.models import TravelAllowanceItem
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _item(event: TravelAllowanceEvent, *, level: str = "3") -> TravelAllowanceItem:
    result = regular_period(
        ccnl_id="tessile-smi", level_code=level, year=2026, month=3, events=(event,)
    )
    return next(i for i in result.pay_items if isinstance(i, TravelAllowanceItem))


@pytest.mark.parametrize(
    ("level", "amount"), [("3", "42.85"), ("8", "56.83")], ids=["worker", "quadro"]
)
def test_four_travel_hours_outside_normal_hours(level: str, amount: str) -> None:
    """Only ERN / 173 counts, not even a quadro's function allowance."""
    item = _item(
        TravelAllowanceEvent(
            date(2026, 3, 10),
            1,
            True,
            "none",
            travel_hours=Decimal(4),
            travel_hours_at_work=Decimal(0),
        ),
        level=level,
    )
    assert item.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("dependants", "amount"), [(0, "926.59"), (1, "1853.17")], ids=["alone", "family"]
)
def test_a_transfer_pays_half_or_a_whole_month(dependants: int, amount: str) -> None:
    """Art. 49 uses half or one full monthly wage depending on dependent family."""
    item = _item(
        TravelAllowanceEvent(
            date(2026, 3, 10),
            1,
            True,
            "none",
            relocation=True,
            dependants=dependants,
        )
    )
    assert item.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("dependants", "amount"), [(0, "926.59"), (1, "1853.17")], ids=["alone", "family"]
)
def test_return_after_transfer_within_five_years(dependants: int, amount: str) -> None:
    """Art. 49 p. 69: dismissal or just-cause resignation within five years.

    The caller verifies the old transfer, termination reason and actual return
    within six months; a return to the original workplace pays the same half or
    whole month as an outward transfer. Level 3: 1853.17 / 2 = 926.585,
    rounded to EUR 926.59; accompanied dependent family earns EUR 1853.17.
    """
    item = _item(
        TravelAllowanceEvent(
            date(2026, 3, 10),
            1,
            True,
            "none",
            relocation=True,
            dependants=dependants,
        )
    )
    assert item.amount == Decimal(amount)
