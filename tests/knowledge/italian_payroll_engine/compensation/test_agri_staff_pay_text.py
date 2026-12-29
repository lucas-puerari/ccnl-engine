"""Signed A021, 18 June 2024, PDF pp. 24, 34-37.

Art. 31 table 1: the national monthly minima from 1 July 2024 are Q
1788.38, 1 1686.76, 2 1541.41, 3 1417.89, 4 1335.93, 5 1278.60,
6 1217.23. Art. 18 adds 100 monthly for Q, fourteen times yearly.
Art. 31 divides monthly contractual pay by 26 daily and 169 hourly.
Art. 34: scatti every biennium, twelve at most, from the following month.
Art. 35: 13th by 15 December, 14th by 10 August; on termination the
instalments use the pay of the month of leaving.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WeeklyHours,
)

pytestmark = pytest.mark.census("impiegati-tecnici-agricoli")


@pytest.mark.parametrize(
    ("level", "minimum", "increment"),
    [
        ("1Q", "1788.38", "33.05"),
        ("1", "1686.76", "33.05"),
        ("2", "1541.41", "29.44"),
        ("3", "1417.89", "26.86"),
        ("4", "1335.93", "24.79"),
        ("5", "1278.60", "23.76"),
        ("6", "1217.23", "22.21"),
    ],
)
def test_national_minimum_and_biennial_increment(
    level: str, minimum: str, increment: str
) -> None:
    """The seven national minima and their fixed biennial increments."""
    agreement = load_ccnl("impiegati-tecnici-agricoli")
    category = next(item for item in agreement.levels if item.code == level)
    assert category.base_salary.value_at(date(2024, 7, 1)) == Decimal(minimum)
    increments = agreement.parameters.seniority_increments
    assert increments.amount_by_level[level].value_at(date(2024, 7, 1)) == Decimal(
        increment
    )
    assert increments.cadence_months == 24
    assert increments.maximum_count == 12


def test_quadri_function_allowance_on_regular_and_extra_month() -> None:
    """Art. 18(b), p. 24: Q gets 100 EUR on top of 1788.38, fourteen times."""
    engine = PayrollEngine.bundled()
    employment = Employment(
        ccnl_id="impiegati-tecnici-agricoli",
        level_code="1Q",
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
    )
    for run, payment_date in (
        (PayrollRun.regular(2026, 8), date(2026, 8, 31)),
        (PayrollRun.fourteenth(2026, 8), date(2026, 8, 10)),
    ):
        result = engine.calculate_period(
            PeriodInput(
                run=run,
                payment_date=payment_date,
                employment=employment,
                employer=EmployerProfile(headcount=Headcount(20)),
                facts=PeriodFacts(),
            )
        )
        assert result.period_gross == Decimal("1888.38")


def test_divisors_and_extra_month_deadlines() -> None:
    """The 26-day and 169-hour bases and the two payment deadlines."""
    agreement = load_ccnl("impiegati-tecnici-agricoli")
    params = agreement.parameters
    assert params.hourly_divisor.value_at(date(2025, 1, 1)) == Decimal(169)
    assert agreement.work_rules is not None
    assert agreement.work_rules.absence_rules is not None
    assert agreement.work_rules.absence_rules.daily_divisor_method == "by_26"
    assert params.additional_months.value_at(date(2025, 1, 1)) == Decimal(14)
    assert params.thirteenth_payment_day is not None
    assert params.fourteenth_payment_day is not None
    assert (params.thirteenth_payment_day.month, params.thirteenth_payment_day.day) == (
        12,
        15,
    )
    assert (params.fourteenth_payment_day.month, params.fourteenth_payment_day.day) == (
        8,
        10,
    )


def test_leaver_at_end_of_fourteenth_year_receives_all_twelve_twelfths() -> None:
    """September through August is twelve months: level 6 gets 1217.23 EUR."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.fourteenth(2026, 8),
            payment_date=date(2026, 8, 10),
            employment=Employment(
                ccnl_id="impiegati-tecnici-agricoli",
                level_code="6",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2025, 9, 1), date(2026, 8, 31)),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    assert result.period_gross == Decimal("1217.23")


def test_contractual_bilateral_contribution_from_recorded_source() -> None:
    """Art. 67, PDF p. 55 delegates the rate to a separate agreement.

    The already-recorded ENPAIA contribution manual (2025, p. 14) quotes
    1.72 EUR monthly for twelve months, split equally: 0.86 EUR each.
    That external manual has not been independently re-read here.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="impiegati-tecnici-agricoli",
                level_code="6",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2025, 1, 1)),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    assert [
        item.amount
        for item in result.pay_items
        if item.item_id.endswith("regular_er") and item.item_id.startswith("cac_")
    ] == [Decimal("0.86")]
    assert [
        item.amount
        for item in result.pay_items
        if item.item_id.endswith("regular_emp") and item.item_id.startswith("cac_")
    ] == [Decimal("0.86")]


def test_half_time_monthly_pay_is_proportional() -> None:
    """Art. 11, PDF p. 16: 19.5/39 of level 6's 1217.23 = 608.62 EUR."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="impiegati-tecnici-agricoli",
                level_code="6",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2025, 1, 1)),
                weekly_hours=WeeklyHours(Decimal("19.5")),
                full_time_weekly_hours=WeeklyHours(Decimal(39)),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    assert result.period_gross == Decimal("608.62")
