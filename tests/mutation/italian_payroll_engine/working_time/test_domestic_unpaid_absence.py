"""An unpaid day of a worker with board and lodging in kind, posted by the run.

Lavoro domestico art. 19 c. 6, level BS live-in: 1053.39 of cash and 199.80 in
kind.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent, OvertimeEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month

_DAY = date(2026, 3, 9)


@pytest.mark.parametrize(
    ("event", "kind", "amount", "tfr"),
    [
        (
            AbsenceEvent(
                _DAY,
                Decimal(8),
                suspends_accrual=False,
                no_pay_due=True,
                working_days=1,
            ),
            "absence_deduction",
            "40.52",
            "89.26",
        ),
        (
            OvertimeEvent(
                _DAY, Decimal(1), hourly_rate=Decimal(5), multiplier=Decimal("1.25")
            ),
            "overtime_earning",
            "6.25",
            "93.29",
        ),
    ],
)
def test_the_day_off_takes_its_board_out_of_the_tfr(
    event: AbsenceEvent | OvertimeEvent, kind: str, amount: str, tfr: str
) -> None:
    """(1253.19 - 40.52 - 7.68) / 13.5 = 89.26; other work leaves the board in.

    The overtime is in the base (art. 41 c. 1): (1253.19 + 6.25) / 13.5 = 93.29.
    """
    result = domestic_month(
        "lavoro-domestico-convivente",
        "BS",
        3,
        event,
        period=EmploymentPeriod(date(2025, 1, 1)),
    )
    amounts: dict[str, Decimal] = {i.kind: i.amount for i in result.pay_items}

    assert amounts[kind] == Decimal(amount)
    assert amounts["tfr_accrual_item"] == Decimal(tfr)
