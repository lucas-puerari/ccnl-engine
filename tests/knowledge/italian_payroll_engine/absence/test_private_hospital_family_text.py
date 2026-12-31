"""Joint AIOP-ARIS CCNL of 8 October 2020, Art. 34(3-4), pp. 47-48."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    ParentalLeaveTaken,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")
_CCNL = "sanita-privata-aiop-aris"


def test_two_half_daily_parental_absences() -> None:
    """P. 47: half of six hours twice; one indemnified day after enhanced months."""
    leave = HourlyParentalLeaveEvent(
        hours=(
            LeaveHours(date(2026, 3, 10), Decimal(3)),
            LeaveHours(date(2026, 3, 11), Decimal(3)),
        ),
        child_born_on=date(2025, 6, 1),
        taken=ParentalLeaveTaken(90, 0, 0),
        average_daily_hours=Decimal(6),
        parental_base_pay=InpsSicknessBase(Decimal("1506.44"), Decimal(0)),
    )
    result = commercio_run(leave, ccnl_id=_CCNL, level_code="A1")
    # 6 x 1,506.44 / 156 off salary; INPS: 30% x (1,506.44 x 13/12) / 30.
    assert [i.amount for i in result.pay_items if i.kind == "absence_deduction"] == [
        Decimal("57.94")
    ]
    assert [i.amount for i in result.pay_items if i.kind == "maternity_item"] == [
        Decimal("16.32")
    ]


def test_disability_permits_keep_ferie_and_the_thirteenth_accrual() -> None:
    """P. 48: 'Tali permessi sono utili'; three days retain the March accruals."""
    event = DisabilityPermitEvent(days=tuple(date(2026, 3, n) for n in (10, 11, 12)))
    without = commercio_run(ccnl_id=_CCNL, level_code="A1")
    paid = commercio_run(event, ccnl_id=_CCNL, level_code="A1")
    # 1,506.44 / 26 x 3 is replaced by the disability permit benefit.
    assert [i.amount for i in paid.pay_items if i.kind == "maternity_item"] == [
        Decimal("173.82")
    ]
    assert [b.accrued for b in paid.leave_balances] == [
        b.accrued for b in without.leave_balances
    ]
    assert [x.months for x in paid.extra_months] == [
        x.months for x in without.extra_months
    ]
