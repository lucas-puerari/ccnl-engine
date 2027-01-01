"""Unionmeccanica-Confapi PAR of art. 21 a), art. 24 and the 2026 renewal.

Full years, hand computed:

- 2027, auto, production area, unit of 50: 104 + 8 (art. 21 a) + 4 (renewal,
  2027-2028) = 116; neither role: 104; roles not stated: 104, inexact;
- 2029, a unit of 50: 104 + 4 (the 2029 hours for all) = 108, the 2027-2028
  hours ended;
- 2026, steel turnista: 104 + 6 x 8 (art. 24) = 152, the shift hours paid
  with the tredicesima.
"""

from __future__ import annotations

import calendar
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.leave.accrual.models import AccrualFacts, MonthService
from italian_payroll_engine.leave.accrual.rules import accrue_month
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket

_AREA = "production_maintenance_area"
_UNIT = "production_unit_50"


def _year(
    year: int, subsector: str | None, roles: frozenset[str] | None, *, shifts: bool
) -> LeaveBalance:
    work = load_ccnl("metalmeccanico-confapi").work_rules
    assert work is not None
    assert work.leave_rules is not None
    account = LeaveAccount()
    for month in range(1, 13):
        days = calendar.monthrange(year, month)[1]
        account = accrue_month(
            account,
            work.leave_rules,
            AccrualFacts(
                year=year,
                month=month,
                service=MonthService(days, days),
                headcount=60,
                subsector=subsector,
                qualifying_shifts=shifts,
                roles=roles,
            ),
        )
    return account.balance(LeaveBucket.ROL, year)


@pytest.mark.parametrize(
    ("year", "subsector", "roles", "shifts", "hours", "exact"),
    [
        (2027, "automotive", frozenset({_AREA, _UNIT}), False, "116", True),
        (2027, "automotive", frozenset({_AREA}), False, "112", True),
        (2027, "general", frozenset({_AREA, _UNIT}), False, "108", True),
        (2027, "automotive", frozenset(), False, "104", True),
        (2027, "automotive", None, False, "104", False),
        (2029, "general", frozenset({_UNIT}), False, "108", True),
        (2026, "steel", frozenset(), True, "152", True),
    ],
)
def test_the_hours_of_the_year(
    year: int,
    subsector: str,
    roles: frozenset[str] | None,
    shifts: bool,
    hours: str,
    exact: bool,
) -> None:
    """104 hours plus those of the sector area, the unit and the year."""
    balance = _year(year, subsector, roles, shifts=shifts)
    assert balance.accrued == Decimal(hours)
    assert balance.exact is exact


def test_the_steel_shift_hours_are_paid_with_the_tredicesima() -> None:
    """Art. 24: 8 hours from 2000, steel turnisti, monetised."""
    work = load_ccnl("metalmeccanico-confapi").work_rules
    assert work is not None
    assert work.leave_rules is not None
    (steel,) = (
        e for e in work.leave_rules.permits[0].extra_hours if e.paid_with_thirteenth
    )
    assert (steel.hours, steel.subsectors, steel.qualifying_shifts) == (
        Decimal(8),
        ("steel",),
        True,
    )
