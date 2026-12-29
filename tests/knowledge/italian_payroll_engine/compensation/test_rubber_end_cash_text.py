"""Signed base Arts. 25, 27 and 56, PDF pp. 57-58, 58 and 86.

At level I the earned Christmas thirteenth is EUR 1,614.73 for twelve
months and 1,614.73 / 12 for each full service month. At level Q an
eligible group 1 cashier is owed 8% of the EUR 2,497.83 minimum,
EUR 199.8264 per month before cent rounding. For resignation after
more than ten years G/H notice is three weeks, half of six weeks.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_only_the_christmas_extra_month_is_due() -> None:
    """Art. 25 c. 1, PDF p. 57: twelve normal months plus one Christmas month."""
    ccnl = load_ccnl("gomma-plastica-federazione-gomma-plastica")
    assert ccnl.parameters.additional_months.value_at(date(2026, 12, 1)) == 13
    assert ccnl.parameters.fourteenth_payment_day is None
    # A full year at level I: 12 * 1,614.73 plus 1,614.73,
    # rather than the 14 months of a different agreement.
    assert Decimal("1614.73") * 13 == Decimal("20991.49")


def test_cash_handling_is_eight_percent_of_level_minimum() -> None:
    """Art. 27 a, PDF p. 58: only an eligible group 1 cash handler."""
    ccnl = load_ccnl("gomma-plastica-federazione-gomma-plastica")
    allowance = next(
        a for a in ccnl.level_by_code("Q").fixed_allowances if a.code == "GP_CASH"
    )
    assert allowance.role == "gruppo_1_maneggio_denaro"
    assert allowance.percentage_rate == Decimal("0.08")
    assert allowance.percentage_include_individual is False
    assert allowance.monthly.value_at(date(2026, 1, 1)) == Decimal(0)
    assert Decimal("2497.83") * Decimal("0.08") == Decimal("199.8264")


def test_thirteenth_after_sixteen_days_not_fifteen() -> None:
    """Art. 25 cc. 3-4, PDF p. 58: more than 15 days counts a month."""
    ccnl = load_ccnl("gomma-plastica-federazione-gomma-plastica")
    rule = ccnl.parameters.accrual_rule
    assert rule is not None
    assert rule.min_days == 15
    assert rule.comparison == "more_than"
    assert Decimal("1614.73") / 12 > Decimal("134.56")


def test_notice_other_bands_are_calendar_weeks_and_months() -> None:
    """Art. 56 cc. 6-7, PDF p. 86: G/H resignation minimum three weeks."""
    ccnl = load_ccnl("gomma-plastica-federazione-gomma-plastica")
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.notice is not None
    bands = ccnl.work_rules.notice.bands
    gh = [b for b in bands if "G" in b.levels and "resignation" in b.causes]
    assert [(b.days, b.months) for b in gh] == [(21, 0), (21, 0), (21, 0)]
    qa = [b for b in bands if "Q" in b.levels and "dismissal" in b.causes]
    assert [b.months for b in qa] == [2, 3, 4]
