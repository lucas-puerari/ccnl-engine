"""2014 signed CCNL arts. 27 bis (p. 31), 36 and 37 (p. 36).

Both sectors receive 32 annual hours in lieu of four abolished holidays;
stone art. 27 bis and wood art. 37 add 16 hours each. For a full month,
32 / 12 = 2.666667 and 16 / 12 = 1.333333 hours accrued. Unused hours
are settled by the end of the following January. Wood D January 2026:
EUR 1,639.71 tabellare plus two old steps at EUR 9.296 and one new at
EUR 14.296 = EUR 1,672.598; at /174, 16h = EUR 153.80 and 32h =
EUR 307.60. The separately elected wood hours bank is not calculated unless the caller
moves hours into it; retaining 16h rather than settling changes January cash
by EUR 153.80 at wood D with the stated seniority.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import LeaveBucket
from italian_payroll_engine.inputs import EmploymentPeriod, LeaveBalance, WorkerCategory
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


@pytest.mark.parametrize(("sector", "level"), [("legno", "D"), ("lapidei", "5")])
def test_annual_permit_hours_in_each_sector(sector: str, level: str) -> None:
    """The two independent subsectors get the same 16 + 32 hourly accrual."""
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(10), subsector=sector),
    )
    annual = {str(b.bucket): round(b.accrued * 12) for b in result.leave_balances}
    assert annual["rol"] == 16
    assert annual["ex_festivita"] == 32


@pytest.mark.parametrize(
    ("start", "end", "hours"),
    [
        (16, 31, Decimal(32) / 12),
        (17, 31, Decimal(0)),
        (1, 15, Decimal(0)),
        (1, 16, Decimal(32) / 12),
    ],
)
def test_abolished_holiday_permits_partial_month(
    start: int, end: int, hours: Decimal
) -> None:
    """Art. 36 p. 36: 32 hours in twelfths on hire or departure.

    Art. 41 p. 37 counts a fraction exceeding fifteen days as one month.
    """
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        month=1,
        employer=EmployerProfile(headcount=Headcount(10), subsector="legno"),
        employment_period=EmploymentPeriod(date(2026, 1, start), date(2026, 1, end)),
    )
    accrued = next(
        balance.accrued
        for balance in result.leave_balances
        if str(balance.bucket) == "ex_festivita"
    )
    assert abs(accrued - hours) < Decimal("0.00001")


@pytest.mark.parametrize(("sector", "level"), [("legno", "D"), ("lapidei", "5")])
@pytest.mark.parametrize(
    ("last_day", "expected"), [(15, Decimal(0)), (16, Decimal(16) / 12)]
)
def test_rol_twelfth_requires_sixteen_service_days(
    sector: str, level: str, last_day: int, expected: Decimal
) -> None:
    """Arts. 27 bis and 37 pp. 31, 36: a fraction over 15 days earns 16/12 hours."""
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.OPERAIO,
        month=1,
        employer=EmployerProfile(headcount=Headcount(10), subsector=sector),
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 1, last_day)),
    )
    accrued = next(
        b.accrued for b in result.leave_balances if b.bucket is LeaveBucket.ROL
    )
    assert abs(accrued - expected) < Decimal("0.00001")


def test_wood_rol_january_settlement_default() -> None:
    """Art. 37 p. 36: 16 unused ROL hours, 1672.598 / 174 * 16 = EUR 153.80."""
    left = (LeaveBalance(LeaveBucket.ROL, 2025, Decimal(16) * 12, Decimal(0)),)
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        month=1,
        employer=EmployerProfile(headcount=Headcount(10), subsector="legno"),
        opening=fresh_tax_year(2026, leave_balances=left),
    )
    assert amounts(result, "leave_") == [Decimal("153.80")]


def test_unused_permits_paid_at_the_following_january_deadline() -> None:
    """The 2025 balance is valued at the pay in effect in January 2026."""
    left = (
        LeaveBalance(LeaveBucket.ROL, 2025, Decimal(16) * 12, Decimal(0)),
        LeaveBalance(LeaveBucket.EX_FESTIVITA, 2025, Decimal(32) * 12, Decimal(0)),
    )
    result = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        month=1,
        opening=fresh_tax_year(2026, leave_balances=left),
    )
    assert sorted(amounts(result, "leave_")) == [Decimal("153.80"), Decimal("307.60")]
