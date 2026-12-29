"""Unionmeccanica-Confapi art. 33: the ferie of a six-day week.

"Ogni settimana di ferie dovrà essere ragguagliata a 5 ovvero 6 giorni
lavorativi" (p. 105): four weeks are 20 days on five days and 24 on six; a
day more past 10 years of service, a week more (5 or 6 days) past 18.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.working_time.week.rules import with_week_days

_DAY = date(2026, 6, 1)


@pytest.mark.parametrize(
    ("days", "months", "expected"),
    [
        (6, 0, Decimal(24)),
        (6, 119, Decimal(24)),
        (6, 120, Decimal(25)),
        (6, 215, Decimal(25)),
        (6, 216, Decimal(30)),
        (5, 0, Decimal(20)),
        (5, 120, Decimal(21)),
        (5, 216, Decimal(25)),
    ],
)
def test_the_ferie_of_the_week(days: int, months: int, expected: Decimal) -> None:
    """Four weeks plus the day of 10 years and the week of 18, on 5 or 6 days."""
    rules = with_week_days(load_ccnl("metalmeccanico-confapi"), days).work_rules
    assert rules is not None
    assert rules.leave_rules is not None
    assert rules.leave_rules.annual_days(months, _DAY) == expected


def test_a_day_left_at_the_end_is_a_twenty_sixth_on_six_days() -> None:
    """The six-day week pays a day left at 1/26, the five-day one at 1/21.625."""
    six = with_week_days(load_ccnl("metalmeccanico-confapi"), 6).work_rules
    five = with_week_days(load_ccnl("metalmeccanico-confapi"), 5).work_rules
    assert six is not None
    assert five is not None
    assert six.leave_rules is not None
    assert five.leave_rules is not None
    assert six.leave_rules.termination is not None
    assert five.leave_rules.termination is not None
    assert six.leave_rules.termination.ferie_divisor == Decimal(26)
    assert five.leave_rules.termination.ferie_divisor == Decimal("21.625")
