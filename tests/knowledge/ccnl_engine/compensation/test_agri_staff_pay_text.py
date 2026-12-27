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

from ccnl_engine.catalog.loaders import load_ccnl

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
    agreement = load_ccnl("impiegati-tecnici-agricoli")
    category = next(item for item in agreement.levels if item.code == level)
    assert category.base_salary.value_at(date(2024, 7, 1)) == Decimal(minimum)
    increments = agreement.parameters.seniority_increments
    assert increments.amount_by_level[level].value_at(date(2024, 7, 1)) == Decimal(
        increment
    )
    assert increments.cadence_months == 24
    assert increments.maximum_count == 12


def test_divisors_and_extra_month_deadlines() -> None:
    agreement = load_ccnl("impiegati-tecnici-agricoli")
    params = agreement.parameters
    assert params.hourly_divisor.value_at(date(2025, 1, 1)) == Decimal(169)
    assert agreement.work_rules.absence_rules.daily_divisor_method == "by_26"
    assert params.additional_months.value_at(date(2025, 1, 1)) == Decimal(14)
    assert (params.thirteenth_payment_day.month, params.thirteenth_payment_day.day) == (
        12,
        15,
    )
    assert (params.fourteenth_payment_day.month, params.fourteenth_payment_day.day) == (
        8,
        10,
    )
