"""Signed base Art. 11 c. 6, PDF p. 37, and Art. 12 c. 4 n. 5.

At level I (EUR 1,614.73), eight night hours of a group 3 guard pay
1,614.73 / 173 * 8 * 30% = EUR 22.40, plus the exclusive-night guard's
EUR 0.05 for the worked day: EUR 22.45. No guard role: EUR 22.40.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NightShiftEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_guard_exclusive_night_adds_five_cents_per_day() -> None:
    """The role amount is in addition to the group 3 ordinary night premium."""
    event = NightShiftEvent(date(2026, 1, 8), hours=Decimal(8), shifts=1)

    def paid(roles: frozenset[str]) -> Decimal:
        result = run(
            "regular",
            1,
            ccnl="gomma-plastica-federazione-gomma-plastica",
            events=(event,),
            employment={
                "level_code": "I",
                "roles": roles,
                "category": WorkerCategory.OPERAIO,
            },
        )
        return sum(
            (i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0)
        )

    assert paid(frozenset()) == Decimal("22.40")
    assert paid(frozenset({"guardiano_esclusivamente_notturno"})) == Decimal("22.45")
