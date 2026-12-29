"""Signed coordinated ABI art. 38 c. 16, pp. 99-100: part-time extra hours."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("hours", "expected"),
    [("1", "13.38"), ("2", "26.76")],
    ids=["one-hour", "two-hours-daily-limit"],
)
def test_two_supplementary_hours_use_the_full_time_hourly_rate(
    hours: str, expected: str
) -> None:
    """Art. 38 c. 16: 2,742.34 / 204.92 = EUR 13.38 per hour, no premium.

    This checks the signed two-hour daily band, not rejection above the limit.
    """
    result = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        OvertimeEvent(
            date(2026, 3, 10), Decimal(hours), kind=OvertimeKind.SUPPLEMENTARY
        ),
        weekly_hours=WeeklyHours(Decimal("18.5")),
    )
    assert sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal(expected)


@pytest.mark.parametrize(
    ("before", "warn"),
    [(Decimal(49), False), (Decimal(50), True)],
    ids=["fiftieth-hour", "fifty-first-hour"],
)
def test_the_annual_supplementary_limit_is_noticed(before: Decimal, warn: bool) -> None:
    """Art. 38 c. 16, signed p. 99: at most 50 hours January to December.

    One hour at 3A1 is 2,742.34 x 13 / 360 / 7.4 = EUR 13.38.
    Hours worked beyond the limit remain paid; the issue reports the breach.
    """
    result = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        OvertimeEvent(
            date(2026, 3, 10),
            Decimal(1),
            kind=OvertimeKind.SUPPLEMENTARY,
            yearly_overtime_hours_before=before,
        ),
        weekly_hours=WeeklyHours(Decimal("18.5")),
    )
    assert sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal("13.38")
    issues = {i.code for i in result.issues}
    assert ("supplementary_annual_limit_passed" in issues) is warn
