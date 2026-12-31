"""ABI arts. 35, 38, 108 and 114 distinguish rest from banked overtime."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, FixedTerm, WeeklyHours
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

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


def test_reduction_rest_is_paid_at_exit() -> None:
    """15.5/12 x 10/30 hours at EUR 2,742.34 / 204.92 pay EUR 5.76."""
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        month=4,
        employment_period=EmploymentPeriod(date(2025, 1, 1), date(2026, 4, 10)),
        opening=fresh_tax_year(leave_balances=()),
    )
    account = result.closing_state.accrual.leave
    balance = account.balance(LeaveBucket.WORKING_TIME_REDUCTION, 2026)
    assert balance.accrued_twelfths == Decimal("15.5") * (Decimal(10) / 30)
    assert [
        item.amount
        for item in result.pay_items
        if "working_time_reduction" in item.item_id
    ] == [Decimal("5.76")]
    assert any(
        issue.code == "working_time_reduction_cashout_reading" and not issue.blocks
        for issue in result.issues
    )


@pytest.mark.parametrize(
    ("last", "hours", "twelfths"), [(5, "29.6", "15.5"), (31, "162.8", "0")]
)
def test_only_a_wholly_unpaid_month_loses_the_reduction(
    last: int, hours: str, twelfths: str
) -> None:
    """Partial unpaid leave keeps 15.5/12 hours; wholly unpaid March gives zero."""
    absence = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(hours),
        end_date=date(2026, 3, last),
        no_pay_due=True,
        suspends_accrual=True,
    )
    result = _run("3A1", PayrollRun.regular(2026, 3), absence)
    balance = result.closing_state.accrual.leave.balance(
        LeaveBucket.WORKING_TIME_REDUCTION, 2026
    )
    assert balance.accrued_twelfths == Decimal(twelfths)


def test_fixed_term_keeps_the_2026_reduction() -> None:
    """Art. 108 c. 9 sets 15.5 rather than 23 hours even for a fixed term."""
    result = commercio_run(
        ccnl_id="bancari-abi", level_code="3A1", contract_type=FixedTerm()
    )
    balance = result.closing_state.accrual.leave.balance(
        LeaveBucket.WORKING_TIME_REDUCTION, 2026
    )
    assert balance.accrued_twelfths == Decimal("15.5")
