"""ABI arts. 35, 38, 108 and 114 distinguish rest from banked overtime."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("year", "hours", "role", "twelfths", "notice"),
    [
        (2026, None, "weekly_working_time_reduction", "15.5", False),
        (2026, "18.5", "", "7.75", False),
        (2027, None, "banked_working_time_reduction", "23", False),
        (2027, None, "weekly_working_time_reduction", "0", False),
        (2027, None, "", "23", True),
    ],
)
def test_reduction_bank(
    year: int, hours: str | None, role: str, twelfths: str, notice: bool
) -> None:
    """One monthly twelfth of 23 or 23 - 7.5 hours, half for 18.5/37."""
    result = _run(
        "3A1",
        PayrollRun.regular(year, 3),
        weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
        roles=frozenset({role}) if role else frozenset(),
    )
    balance = result.closing_state.accrual.leave.balance(
        LeaveBucket.WORKING_TIME_REDUCTION, year
    )
    assert balance.residual_twelfths == Decimal(twelfths)
    assert (
        any(
            issue.code == "working_time_reduction_election_not_stated"
            and not issue.blocks
            for issue in result.issues
        )
        is notice
    )


def test_day_shift_schedule_banks_eleven_hours_instead() -> None:
    """The art. 110 schedule credits 11/12 hours per month, not 15.5/12."""
    result = _run(
        "3A1",
        PayrollRun.regular(2026, 3),
        weekly_hours=WeeklyHours(Decimal(37)),
        roles=frozenset({"day_shift_allowance_schedule_37_hours"}),
    )
    balance = result.closing_state.accrual.leave.balance(
        LeaveBucket.WORKING_TIME_REDUCTION, 2026
    )
    assert balance.accrued_twelfths == 11
    assert result.period_gross == Decimal("2742.34")


def test_reduction_rest_is_not_paid_at_exit() -> None:
    """15.5 x 10/30 twelfths are rest only; no EUR 13.38 hourly payout."""
    result = _run("3A1", PayrollRun.regular(2026, 4), ended=date(2026, 4, 10))
    account = result.closing_state.accrual.leave
    balance = account.balance(LeaveBucket.WORKING_TIME_REDUCTION, 2026)
    assert balance.accrued_twelfths == Decimal("15.5") * (Decimal(10) / 30)
    items = {item.item_id for item in result.pay_items}
    assert not any("working_time_reduction" in item_id for item_id in items)
    codes = {issue.code for issue in result.issues}
    assert "working_time_reduction_not_paid" in codes
