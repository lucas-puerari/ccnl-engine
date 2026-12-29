"""Signed base Art. 11 cc. 2-4, PDF pp. 36-37.

At level I (EUR 1,614.73), the normal extra hour past 40 and up to
45 or 48 is 1,614.73 / 173 = EUR 9.33. Hours beyond that week up to
60 are EUR 11.01 (18%), the 61st EUR 11.67 (25%), and the 62nd
EUR 12.60 (35%), with each hour rounded to the cent.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


@pytest.mark.parametrize(
    ("role", "before", "amount"),
    [
        ("discontinuo_9_ore", 40, "9.33"),
        ("discontinuo_9_ore", 45, "11.01"),
        ("discontinuo_10_ore", 47, "9.33"),
        ("discontinuo_10_ore", 48, "11.01"),
        ("discontinuo_10_ore", 60, "11.67"),
        ("discontinuo_10_ore", 61, "12.60"),
    ],
)
def test_discontinuous_hour_uses_its_own_week(
    role: str, before: int, amount: str
) -> None:
    """The role replaces, not stacks on, the regular Art. 12 overtime table."""
    result = run(
        "regular",
        1,
        ccnl="gomma-plastica-federazione-gomma-plastica",
        events=(
            OvertimeEvent(
                date(2026, 1, 8),
                Decimal(1),
                kind=OvertimeKind.WEEKDAY,
                weekly_hours_before=Decimal(before),
            ),
        ),
        employment={"level_code": "I", "roles": frozenset({role})},
    )
    amounts = [i.amount for i in result.pay_items if "_evt0" in i.item_id]
    assert amounts == [Decimal(amount)]
