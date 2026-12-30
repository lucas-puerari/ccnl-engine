"""2013 arts. 76, 77 and 84, signed PDF pp. 56-60: permits and January settlement.

Five abolished holidays and the patron saint become six days. Guards receive
six further days, fourteen on 5+1 (seven of art. 76 and one more of art. 84);
on 6+1+1 art. 77 absorbs them all; administrative staff three instead.
A day at level 4 in April 2026 is 1,468.88 / 26 = EUR 56.50.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


@pytest.mark.parametrize(
    ("roles", "rota", "ex_holiday", "rol"),
    [
        (None, "5+1", "28.25", "65.91"),
        (None, "6+1+1", None, None),
        (frozenset(), None, "28.25", "28.25"),
        (frozenset({"amministrativo"}), None, "42.37", None),
    ],
    ids=["guard-5-plus-1", "guard-6-plus-1-plus-1", "guard-other", "administrative"],
)
def test_one_month_of_permits_on_exit(
    roles: frozenset[str] | None,
    rota: str | None,
    ex_holiday: str | None,
    rol: str | None,
) -> None:
    """One twelfth of 6+14, none, 6+6 or 6+3 days at the daily quota."""
    result = commercio_run(
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(
            date(2026, 4, 1), date(2026, 4, 30), TerminationCause.RESIGNATION
        ),
        month=4,
        roles=roles,
        rota=rota,
    )
    for bucket, due in (("ex_festivita", ex_holiday), ("rol", rol)):
        expected = [] if due is None else [Decimal(due)]
        assert amounts(result, f"leave_{bucket}") == expected


def test_last_years_days_are_paid_with_january() -> None:
    """Each unspent eight-hour day pays January's 1,418.88 / 26 = EUR 54.57."""
    opening = PeriodState.zero()
    account = LeaveAccount((
        LeaveBalance(LeaveBucket.ROL, 2025, Decimal(96), Decimal(0)),
        LeaveBalance(LeaveBucket.EX_FESTIVITA, 2025, Decimal(96), Decimal(0)),
    ))
    opening = replace(opening, accrual=replace(opening.accrual, leave=account))
    result = commercio_run(
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        month=1,
        opening=opening,
    )
    assert amounts(result, "leave_ex_festivita") == [Decimal("54.57")]
    assert amounts(result, "leave_rol") == [Decimal("54.57")]
