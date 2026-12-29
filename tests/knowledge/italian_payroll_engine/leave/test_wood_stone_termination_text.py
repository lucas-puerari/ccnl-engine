"""2014 signed CCNL art. 41 PDF p. 37, ferie left upon termination.

Wood D, EUR 1,639.71 tabular pay, one unused old day plus 20 / 12
new days gives 2 2/3 days: 2 2/3 x 8 x 1,639.71 / 174 = EUR 201.04.
One old ROL hour plus 16 / 12 new hours gives 2 1/3 hours:
2 1/3 x 1,639.71 / 174 = EUR 21.99 (Art. 42, p. 37).
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import LeaveBucket
from italian_payroll_engine.inputs import EmploymentPeriod, LeaveBalance, WorkerCategory
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_ferie_and_rol_left_at_resignation_are_paid() -> None:
    """The leaver takes both the unused opening balance and January ratei."""
    left = (
        LeaveBalance(LeaveBucket.FERIE, 2025, Decimal(12), Decimal(0)),
        LeaveBalance(LeaveBucket.ROL, 2025, Decimal(12), Decimal(0)),
    )
    paid = commercio_run(
        month=1,
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 1, 31)),
        opening=fresh_tax_year(2026, leave_balances=left),
    )
    amounts = {
        item.item_id.split("_")[1]: item.amount
        for item in paid.pay_items
        if item.item_id.startswith("leave_")
    }
    assert amounts["ferie"] == Decimal("201.04")
    assert amounts["rol"] == Decimal("21.99")


@pytest.mark.parametrize(("hired", "expected"), [(16, "125.65"), (17, "0")])
def test_ferie_month_credit_requires_more_than_fifteen_days(
    hired: int, expected: str
) -> None:
    """Sixteen January days earn 20 / 12 days; fifteen earn no rateo."""
    paid = commercio_run(
        month=1,
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        employment_period=EmploymentPeriod(date(2026, 1, hired), date(2026, 1, 31)),
    )
    ferie = sum(
        (i.amount for i in paid.pay_items if i.item_id.startswith("leave_ferie")),
        Decimal(0),
    )
    assert ferie == Decimal(expected)


@pytest.mark.parametrize(("last_day", "expected"), [(15, "0"), (16, "125.65")])
def test_ferie_paid_on_dismissal_at_fifteen_day_boundary(
    last_day: int, expected: str
) -> None:
    """Art. 41 p. 37: dismissal pays a twelfth after over fifteen days."""
    paid = commercio_run(
        month=1,
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 1, last_day)),
    )
    ferie = sum(
        (
            item.amount
            for item in paid.pay_items
            if item.item_id.startswith("leave_ferie")
        ),
        Decimal(0),
    )
    assert ferie == Decimal(expected)
