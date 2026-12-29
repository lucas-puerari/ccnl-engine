"""Signed ABI art. 38(2)(b), PDF p. 94: part-time new-hire induction."""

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


def test_induction_past_the_daily_part_time_schedule_pays_normal_hours() -> None:
    """Art. 38(2)(b): 3 extra hours x (2,742.34 / 204.92) = EUR 40.15.

    This is new-hire induction, not the daily two-hour supplementary limit.
    Caller reports the qualifying training hours as supplementary work; the
    general limit warning is not an entitlement to withhold their pay.
    """
    result = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        OvertimeEvent(date(2026, 3, 10), Decimal(3), kind=OvertimeKind.SUPPLEMENTARY),
        hired=date(2026, 3, 1),
        weekly_hours=WeeklyHours(Decimal("18.5")),
    )
    assert sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal("40.15")
