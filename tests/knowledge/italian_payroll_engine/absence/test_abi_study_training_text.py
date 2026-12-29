"""ABI arts. 38(2)(d-e), 69(2),(4-5), signed pp. 95, 180-181.

At level 3A1 March 2026 the pay is EUR 2,742.34. An unpaid hour
costs 2,742.34 x 13 / 360 / 7.4 = EUR 13.38, so five cost EUR 66.91;
a full 7.4-hour day costs EUR 99.03. Approved paid study time
must not be submitted as an AbsenceEvent, which is an unpaid event.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_a_calendar_day_of_approved_unpaid_study_leave() -> None:
    """Art. 69(5), p. 181: one of up to 30 unpaid calendar days in a cycle.

    This is the one-day amount, not the application/three-cycle limit.
    """
    day = date(2026, 3, 10)
    unpaid = AbsenceEvent(
        day,
        Decimal("7.4"),
        end_date=day,
        working_days=1,
        no_pay_due=True,
        reason="unpaid_study_leave",
    )
    result = _run("3A1", PayrollRun.regular(2026, 3), unpaid)
    assert result.unpaid_absence_deduction == Decimal("99.03")


@pytest.mark.parametrize("reason", ["exam_travel", "annual_study_hours"])
def test_approved_study_hours_remain_paid(reason: str) -> None:
    """Art. 69(2),(4), pp. 180-181: five paid hours keep EUR 2,742.34.

    The firm determines qualifying exam travel or the four five-hour days;
    it does not enter the approved time as an unpaid AbsenceEvent.
    """
    day = date(2026, 3, 10)
    unpaid = AbsenceEvent(day, Decimal(5), end_date=day, reason=reason)
    regular = _run("3A1", PayrollRun.regular(2026, 3))
    deduction = _run("3A1", PayrollRun.regular(2026, 3), unpaid)
    assert regular.period_gross == Decimal("2742.34")
    assert regular.unpaid_absence_deduction == 0
    assert deduction.unpaid_absence_deduction == Decimal("66.91")


def test_part_time_training_retains_its_24_paid_hours() -> None:
    """Art. 38(2)(e), p. 95: 24 paid training hours are not prorated.

    Three of those hours in the part-time schedule keep the half-time
    EUR 1,371.17 month, rather than deducting the full-time hourly amount.
    The firm's course ledger enforces the 24-hour entitlement.
    """
    hours = WeeklyHours(Decimal("18.5"))
    month = PayrollRun.regular(2026, 3)
    regular = _run("3A1", month, weekly_hours=hours)
    unpaid = AbsenceEvent(date(2026, 3, 10), Decimal(3), reason="training")
    withheld = _run("3A1", month, unpaid, weekly_hours=hours)
    assert regular.period_gross == Decimal("1371.17")
    assert regular.unpaid_absence_deduction == 0
    assert withheld.unpaid_absence_deduction == Decimal("40.15")


def test_thirteen_extra_training_hours_inside_the_shift_are_paid() -> None:
    """Art. 80(3)(b), p. 201: 13 of the extra 26 hours are paid.

    At 3A1, three hours inside the normal shift retain EUR 2,742.34;
    wrongly marking them unpaid would cost 3 x 13.38 = EUR 40.15.
    The firm verifies the annual 13-hour quota before sending its events.
    """
    month = PayrollRun.regular(2026, 3)
    paid = _run("3A1", month)
    incorrectly_unpaid = _run(
        "3A1", month, AbsenceEvent(date(2026, 3, 10), Decimal(3), reason="training")
    )
    assert paid.period_gross == Decimal("2742.34")
    assert paid.unpaid_absence_deduction == 0
    assert incorrectly_unpaid.unpaid_absence_deduction == Decimal("40.15")
