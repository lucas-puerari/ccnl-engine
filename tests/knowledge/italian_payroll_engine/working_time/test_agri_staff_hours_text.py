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

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
)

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


@pytest.mark.parametrize(
    ("kind", "before", "hours", "expected"),
    [
        (OvertimeKind.SUPPLEMENTARY, "249", "2", "18.01"),
        (OvertimeKind.SUPPLEMENTARY, "250", "4", "38.89"),
        (OvertimeKind.ELASTIC_INCREASE, None, "1", "8.28"),
        (OvertimeKind.ELASTIC_PLACEMENT, None, "1", "1.08"),
    ],
)
def test_part_time_supplementary_and_elastic_hours(
    kind: OvertimeKind, before: str | None, hours: str, expected: str
) -> None:
    """Art. 11, pp. 16-17: level 6 / 169, +15%; beyond 250 of 1000 h +35%.

    At hour 249, two hours cost (1217.23 / 169) * (1.15 + 1.35) =
    18.01 EUR; four above the threshold cost (1217.23 / 169) * 4 *
    1.35 = 38.89 EUR. One added elastic hour costs 1217.23 / 169 *
    1.15 = 8.28 EUR; one relocated hour is already paid by the month,
    so its premium is 1217.23 / 169 * 0.15 = 1.08 EUR.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="impiegati-tecnici-agricoli",
            level_code="6",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(
                OvertimeEvent(
                    date(2026, 3, 12),
                    Decimal(hours),
                    kind=kind,
                    supplementary_hours_before=(
                        None if before is None else Decimal(before)
                    ),
                    agreed_annual_hours=None if before is None else Decimal(1000),
                ),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal(expected)


def test_holiday_night_premium() -> None:
    """Arts. 20(e), 22, pp. 27-28: 1417.89 / 169 * 2 * 165% = 27.69 EUR."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=12),
            payment_date=date(2026, 12, 27),
            ccnl_id="impiegati-tecnici-agricoli",
            level_code="3",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(
                HolidayWorkEvent(
                    date(2026, 12, 25),
                    hours=Decimal(2),
                    kind=HolidayWorkKind.NIGHT_HOLIDAY,
                ),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal("27.69")


def test_work_on_weekday_holiday_is_paid_in_addition_to_monthly_pay() -> None:
    """Art. 22, PDF p. 28: 2 hours at level 3: 1417.89/169*2*1.5 = 25.17."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=12),
            payment_date=date(2026, 12, 27),
            ccnl_id="impiegati-tecnici-agricoli",
            level_code="3",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(HolidayWorkEvent(date(2026, 12, 25), hours=Decimal(2)),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    assert sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal("25.17")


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
