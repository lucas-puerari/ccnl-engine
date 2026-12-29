"""Confesercenti, the weeks of flexible working time (arts. 140-143, 2026 text).

Pages 111-113, the words of the Commercio text.  Art. 140: up to 44 hours a week
for 16 weeks, only the hours given back.  Art. 141: up to 48 hours for 16 weeks,
"un incremento del monte ore annuo dei permessi retribuiti di cui all'art. 161
pari a 45 minuti per ciascuna settimana di superamento dell'orario normale
settimanale".  Art. 142: 45 minutes up to 44 hours for 24 weeks (point 1), 70 up
to 48 for 24 (point 2).

Art. 143: the hours of the bank not taken "saranno liquidate con la maggiorazione
prevista per le ore di straordinario corrispondente entro e non oltre il 31
dicembre dell'anno successivo"; art. 140 pays alike the hours not recovered at the
end of its programme.  The employer states them as overtime of the month that pays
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

pytestmark = pytest.mark.census("terziario-confesercenti")

_CCNL = "terziario-confesercenti"


@pytest.mark.parametrize(
    ("hours", "programme", "weeks", "permit"),
    [
        ("44", "44", 16, "0"),
        ("44", "44", 24, "0.75"),
        ("46", "48", 16, "0.75"),
        ("46", "48", 24, "1.17"),
        ("40", "48", 24, "0"),
    ],
    ids=["140", "142-1", "141", "142-2", "normal-week"],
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
