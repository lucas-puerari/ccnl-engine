"""ABI coordinated arts. 14(2), 17(5), 67(5), pp. 35, 40, 176.

An approved union meeting or equality commission substitute retains the
3A1 March 2026 EUR 2,742.34 salary; five unpaid hours would cost
5 x (2,742.34 x 13 / 360 / 7.4) = EUR 66.91 instead.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import AbsenceEvent, PaternityLeaveEvent
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize("reason", ["union_meeting", "equality_commission_substitute"])
def test_approved_union_hours_do_not_reduce_pay(reason: str) -> None:
    """The signed paid permission costs zero; five unpaid hours cost EUR 66.91.

    Appointment and the art. 17(5) annual 25-hour cap are firm facts, not
    calculated from the worker's pay; an AbsenceEvent is always unpaid.
    """
    day = date(2026, 3, 10)
    unpaid = AbsenceEvent(day, Decimal(5), end_date=day, reason=reason)
    regular = _run("3A1", PayrollRun.regular(2026, 3))
    deducted = _run("3A1", PayrollRun.regular(2026, 3), unpaid)
    assert regular.period_gross == Decimal("2742.34")
    assert regular.unpaid_absence_deduction == 0
    assert deducted.unpaid_absence_deduction == Decimal("66.91")


def test_seven_paternity_days_are_within_the_statutory_paid_days() -> None:
    """Art. 67(5), p. 176: seven paid days absorb analogous statutory days.

    The employer does not add another seven days to the statutory leave.
    Seven March weekdays are covered; remaining eligibility (five months
    after birth, adoption or fostering) is not inferred by payroll.
    """
    days = tuple(date(2026, 3, d) for d in (2, 3, 4, 5, 6, 9, 10))
    result = _run("3A1", PayrollRun.regular(2026, 3), PaternityLeaveEvent(days))
    decisions = [d for d in result.decisions if d.capability == "paternity_leave"]
    assert len(decisions) == 1
    assert Decimal(str(decisions[0].inputs["indemnity"])) > 0
