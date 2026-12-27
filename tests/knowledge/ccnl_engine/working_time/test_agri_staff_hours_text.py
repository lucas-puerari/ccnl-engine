"""A021 18 June 2024, PDF pp. 26-31.

Art. 19: 39 hours per week; art. 20: weekday overtime +30%, ordinary
night +50%, holiday overtime +60%, holiday night +65%. When overtime is
banked, only the premium is paid immediately, and the ordinary hour becomes
rest. Art. 22: 4 November is a working day; its celebration is the first
Sunday of November. 4 October is not in the closed list. Art. 23: thirty
paid working days of holiday leave, including the first year.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.inputs import EmploymentPeriod
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId
from ccnl_engine.working_time.inputs import OvertimeEvent

pytestmark = pytest.mark.census("impiegati-tecnici-agricoli")


def test_overtime_banking_and_annual_leave() -> None:
    """The bank premium is whole; holiday leave is thirty working days."""
    rules = load_ccnl("impiegati-tecnici-agricoli").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    assert rules.leave_rules is not None
    assert rules.time_supplements.overtime_bank_share == Decimal(1)
    assert rules.leave_rules.default_annual_days == Decimal(30)
    assert rules.leave_rules.entitlement_tiers[0].annual_days == Decimal(30)


def test_bank_pays_only_the_premium() -> None:
    """Four hours at level 3: 1417.89 / 169 * 4 * 30% = 10.07 euros."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="impiegati-tecnici-agricoli",
            level_code="3",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(OvertimeEvent(date(2026, 3, 12), Decimal(4), banked=True),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal("10.07")


def test_sunday_national_holidays_are_a_closed_list() -> None:
    """November's shifted celebration is included, but 4 October is not."""
    rules = load_ccnl("impiegati-tecnici-agricoli").work_rules
    assert rules is not None
    assert rules.sunday_holidays is not None
    assert set(rules.sunday_holidays.holidays) == {
        "04-25",
        "05-01",
        "06-02",
        "11-04",
    }
    assert "10-04" not in rules.sunday_holidays.holidays
