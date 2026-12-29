"""The rests absorbed in a run of Edilizia cooperative (Art. 47), level 3.

An hour is 11.357514; a week of 36 hours absorbs 88 / 52 hours: 19.22.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import ShiftWorkEvent
from italian_payroll_engine.working_time.event_kinds import ShiftKind
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

_WORKER = "edilizia-cooperative-ancpl 3 operaio turni_sei_per_sei"


@pytest.mark.parametrize(
    ("paid", "shift", "rests", "absorbed"),
    [(160, 36, ["70.73"], "19.22"), (8, 36, [], "4.50"), (0, 36, [], None)],
    ids=["a_week", "never_below_zero", "no_hours_paid"],
)
def test_the_rests_of_the_run(
    paid: int, shift: int, rests: list[str], absorbed: str | None
) -> None:
    """The rests lose the hours absorbed, down to nothing."""
    event = ShiftWorkEvent(date(2026, 3, 10), hours=Decimal(shift), kind=ShiftKind.DAY)
    result = building_payslip(_WORKER, hours=paid, events=(event,))
    items = [i.amount for i in result.pay_items if "riposi_annui" in i.item_id]
    assert items == [Decimal(x) for x in rests]
    stated = [
        d.inputs.get("absorbed")
        for d in result.decisions
        if d.rule.endswith("[RIPOSI_ANNUI]")
    ]
    assert stated == [None if absorbed is None else Decimal(absorbed)]


def test_the_cassa_edile_keeps_its_accrual() -> None:
    """The 18.5% has no hours absorbed: 160 x 11.357514 x 18.5% = 336.18."""
    event = ShiftWorkEvent(date(2026, 3, 10), hours=Decimal(36), kind=ShiftKind.DAY)
    result = building_payslip(_WORKER, hours=160, events=(event,))
    decisions = [
        d
        for d in result.decisions
        if "hourly_pay.percentages[" in d.rule and "RIPOSI" not in d.rule
    ]
    assert [(d.amount, "absorbed" in d.inputs) for d in decisions] == [
        (Decimal("336.18"), False)
    ]
