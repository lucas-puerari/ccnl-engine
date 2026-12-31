"""Fiavet paid leave and permits at level 4, monthly minimum EUR 1640.69.

2019 pp. 45-46 art. 108: "riduzione dell’orario annuale pari a 104 ore";
32 former-holiday hours are included; leftovers are payable or carry to
June. The 2024 renewal PDF p. 22 protects permit accrual on parental leave.
2019 p. 50 art. 124: "ferie nella misura di ventisei giorni".
2024 renewal PDF pp. 22-23 art. 125 keeps current pay on ferie and cumulates
partial calendar months; c. 9 protects parental leave for ferie accrual.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import (
    LeaveTakenEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_AGREEMENT = "agenzie-viaggio-fiavet"
pytestmark = pytest.mark.census(_AGREEMENT)


def _accrued(result: PeriodResult, bucket: LeaveBucket) -> Decimal:
    return next(b.accrued for b in result.leave_balances if b.bucket is bucket)


def test_annual_leave_monthly_credit_and_pay() -> None:
    """In March, two ferie days leave all EUR 1640.69 payable; accrue 26/12 days."""
    taken = LeaveTakenEvent(date(2026, 3, 10), LeaveBucket.FERIE, Decimal(2))
    result = run("regular", 3, ccnl=_AGREEMENT, events=(taken,))
    assert result.period_gross == Decimal("1640.69")
    assert _accrued(result, LeaveBucket.FERIE) == Decimal(26) / 12


def test_permit_hours_include_former_holidays() -> None:
    """March accrues (72 + 32) / 12 hours in one pool, not 104 + 32."""
    result = run("regular", 3, ccnl=_AGREEMENT)
    assert _accrued(result, LeaveBucket.ROL) == Decimal(104) / 12
    assert not any(b.bucket is LeaveBucket.EX_FESTIVITA for b in result.leave_balances)


def test_ferie_and_permits_cumulate_short_calendar_months() -> None:
    """March 20-31 and April 1-10: 12 + 10 = 22 days for one rateo, not zero."""
    hired = date(2026, 3, 20)
    march = run("regular", 3, ccnl=_AGREEMENT, hired=hired)
    assert _accrued(march, LeaveBucket.FERIE) == 0
    assert _accrued(march, LeaveBucket.ROL) == 0
    april = run(
        "regular",
        4,
        ccnl=_AGREEMENT,
        hired=hired,
        ended=date(2026, 4, 10),
        opening=march.closing_state,
    )
    assert amount(april, "leave_ferie_2026-04-regular") == Decimal("136.72")
    assert amount(april, "leave_rol_2026-04-regular") == Decimal("82.67")


def test_carried_permits_pay_the_current_hourly_quotient_in_june() -> None:
    """Ten 2025 hours left: June 2026 pays 10 x 1640.69 / 172 = 95.39."""
    opening = PeriodState.zero()
    left = LeaveBalance(LeaveBucket.ROL, 2025, Decimal(120), Decimal(0))
    opening = replace(
        opening, accrual=replace(opening.accrual, leave=LeaveAccount((left,)))
    )
    result = run(
        "regular",
        6,
        ccnl=_AGREEMENT,
        opening=opening,
        employer={"permit_carryover": True},
    )
    assert amount(result, "leave_rol_2026-06-regular") == Decimal("95.39")


def test_full_parental_month_keeps_both_leave_credits() -> None:
    """April parental leave still earns 26/12 days and 104/12 permit hours."""
    leave = ParentalLeaveEvent(
        date(2026, 4, 1),
        date(2026, 4, 30),
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
    )
    result = run("regular", 4, ccnl=_AGREEMENT, events=(leave,))
    assert _accrued(result, LeaveBucket.FERIE) == Decimal(26) / 12
    assert _accrued(result, LeaveBucket.ROL) == Decimal(104) / 12
