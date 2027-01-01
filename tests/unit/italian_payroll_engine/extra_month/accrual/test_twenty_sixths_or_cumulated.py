"""The higher of 26ths and cumulated days: Pubblici Esercizi art. 127 c. 3.

A seasonal fixed term extended by the rest of its overtime counts a fraction
of a month in 26ths, read for the worker never below the cumulated days of
art. 183 c. 2.  Every count is read off the calendar by hand.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.models import AccrualComparison
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.models import MonthAccrualRule
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)

_TREDICESIMA = ExtraMonthSchedule(
    kind=ExtraMonthKind.THIRTEENTH,
    name="tredicesima",
    payment_month=12,
    accrual_window_start_month=1,
)
_RULE = MonthAccrualRule(
    min_days=None, comparison=AccrualComparison.WORKING_DAYS_26_OR_CUMULATED
)


@pytest.mark.parametrize(
    ("hired", "ended", "months", "units"),
    [
        # 1-3 October 2026 (Thursday-Saturday): 3/26 against 3 days, nothing.
        (date(2026, 6, 1), date(2026, 10, 3), 4, Decimal(3) / 26),
        # 15-30 June 16 days, 14 worked, + 3: 17/26 against 19 days, 1 rateo.
        (date(2026, 6, 15), date(2026, 10, 3), 3, Decimal(1)),
        # 15-30 June alone: 14/26 against 16 days, 1 rateo.
        (date(2026, 6, 15), date(2026, 9, 30), 3, Decimal(1)),
        # 1-12 October, 10 worked (Sundays 4 and 11): 10/26 against 12 days.
        (date(2026, 6, 1), date(2026, 10, 12), 4, Decimal(10) / 26),
    ],
    ids=["3_days", "19_days", "16_days", "12_days"],
)
def test_the_higher_count_of_the_window(
    hired: date, ended: date, months: int, units: Decimal
) -> None:
    """Whole months count one each; the fractions take the higher count."""
    accrual = ExtraMonthAccrual.of(
        _TREDICESIMA, 2026, EmploymentPeriod(hired, ended), rule=_RULE
    )

    assert (accrual.months, accrual.day_units) == (months, units)


def test_a_rule_beside_others_adds_its_own_count() -> None:
    """A dated change of rule sums each rule's own fractions."""
    before = MonthAccrualRule(
        min_days=None, comparison=AccrualComparison.CUMULATED_FRACTIONS
    )
    rule = MonthAccrualRule(
        min_days=None,
        comparison=AccrualComparison.WORKING_DAYS_26_OR_CUMULATED,
        valid_from=date(2026, 7, 1),
        previous=before,
    )
    # June 15-30 cumulated: 16 days, 1 rateo; October 1-3: 3/26.
    accrual = ExtraMonthAccrual.of(
        _TREDICESIMA,
        2026,
        EmploymentPeriod(date(2026, 6, 15), date(2026, 10, 3)),
        rule=rule,
    )

    assert (accrual.months, accrual.day_units) == (3, 1 + Decimal(3) / 26)
