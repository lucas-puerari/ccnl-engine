"""DMO arts. 122 and 123: the weeks of flexible working time.

Testo Unico of 29 September 2025, PDF pp. 40-41.  Art. 122: up to "44 ore
settimanali, per un massimo di 16 settimane", only the hours given back; the
programmes of the second level up to 48 hours for 16 weeks and up to 44 for 24, 45
minutes of permit "per ciascuna settimana di superamento dell'orario normale
settimanale"; up to 48 for 24, "70 minuti".  Hours not given back are paid as
overtime (art. 123): the employer states them as overtime of the month that pays
them.  Level IV at 1,823.00: 8 x 1,823.00 / 168 x 1.15 = 99.83.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    FlexibilityWeekEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_CCNL = "dmo-federdistribuzione"


@pytest.mark.parametrize(
    ("hours", "programme", "weeks", "permit"),
    [
        ("44", "44", 16, "0"),
        ("44", "44", 24, "0.75"),
        ("46", "48", 16, "0.75"),
        ("46", "48", 24, "1.17"),
        ("40", "48", 24, "0"),
    ],
    ids=["44-for-16", "44-for-24", "48-for-16", "48-for-24", "normal-week"],
)
def test_the_permit_of_each_programme(
    hours: str, programme: str, weeks: int, permit: str
) -> None:
    """The permit is credited and the pay of the month is the same."""
    week = FlexibilityWeekEvent(
        date(2026, 3, 9), Decimal(hours), Decimal(programme), weeks
    )
    result = commercio_run(week, ccnl_id=_CCNL, level_code="IV")
    twelfths = sum(
        Decimal(b.accrued_twelfths)
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.FLESSIBILITA
    )

    assert (Decimal(twelfths) / 12).quantize(Decimal("0.01")) == Decimal(permit)
    assert result.period_gross == Decimal("1823.00")
    assert not [i for i in result.issues if i.code.startswith("flexibility")]


def test_the_hours_left_are_paid_with_the_overtime_premium() -> None:
    """Eight hours at 15%: 99.83."""
    hours = OvertimeEvent(date(2026, 3, 31), Decimal(8), kind=OvertimeKind.WEEKDAY)
    result = commercio_run(hours, ccnl_id=_CCNL, level_code="IV")

    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert paid == [Decimal("99.83")]
