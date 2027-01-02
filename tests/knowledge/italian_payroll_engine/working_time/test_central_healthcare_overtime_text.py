"""Area Funzioni Centrali art. 71 c. 3 (CCNL of 9 March 2020, PDF p. 71).

Overtime of the healthcare managers: the hour of c. 4 plus "15% per lavoro
straordinario diurno" and 50% for "orario notturno festivo".

Four hours at a stated 30.00: x 1.15 = 138.00, x 1.50 = 180.00.
Without a stated rate, c. 4 uses (3,846.60 + 320.55) / 156 = 26.7125.
Four hours times 1.15, 1.30 and 1.50 pay 122.88, 138.91 and 160.28.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("dirigenza-funzioni-centrali-aran")
@pytest.mark.parametrize(
    ("kind", "amount"),
    [(OvertimeKind.WEEKDAY, "138.00"), (OvertimeKind.NIGHT_HOLIDAY, "180.00")],
    ids=["day", "night-holiday"],
)
def test_four_hours_of_a_healthcare_manager(kind: OvertimeKind, amount: str) -> None:
    """The percentage of the kind of hour on the stated hour."""
    extra = OvertimeEvent(date(2026, 3, 12), Decimal(4), Decimal("30.00"), kind=kind)

    result = regular_period(
        ccnl_id="dirigenza-funzioni-centrali-aran",
        level_code="DIRIGENTE_SANITARIO",
        month=3,
        events=(extra,),
    )

    paid = sum(i.amount for i in result.pay_items if "_evt0" in i.item_id)
    assert paid == Decimal(amount)


@pytest.mark.census("dirigenza-funzioni-centrali-aran")
@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.WEEKDAY, "122.88"),
        (OvertimeKind.NIGHT, "138.91"),
        (OvertimeKind.NIGHT_HOLIDAY, "160.28"),
    ],
    ids=["day", "night", "night-holiday"],
)
def test_four_hours_at_the_contract_rate(kind: OvertimeKind, amount: str) -> None:
    """The overtime hour includes only the tabellare and its thirteenth rateo."""
    extra = OvertimeEvent(date(2026, 3, 12), Decimal(4), kind=kind)
    result = regular_period(
        ccnl_id="dirigenza-funzioni-centrali-aran",
        level_code="DIRIGENTE_SANITARIO",
        month=3,
        events=(extra,),
    )
    paid = sum(i.amount for i in result.pay_items if "_evt0" in i.item_id)
    assert paid == Decimal(amount)
