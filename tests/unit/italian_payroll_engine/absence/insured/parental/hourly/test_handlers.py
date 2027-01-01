"""A parental leave by the hour, Metalmeccanico Federmeccanica C3.

C3, 2158.26 EUR a month, hourly divisor 173, an average day of 8 hours:
4 hours of leave on 2 to 5 March 2026, two days of leave of a child born
on 1 June 2025, its maternity ended on 1 September 2025: the 2025 cohort
pays three months at 80% while the child is under six.

- Deduction: 16 hours at 2158.26 / 173: 199.61, out of the INPS and TFR
  bases.
- Indemnity: the daily base on the pay of the run, 2158.26 / 30 plus the
  rateo of the 13th, 2158.26 / 360: 77.937; four half days at 80%: 77.937
  * 0.80 * 4 / 2 = 124.70.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from fractions import Fraction
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.parental.hourly.rules import (
    HourlyDays,
    hourly_top_up,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    ParentalLeaveTaken,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.rules import MonthPay

_BORN = date(2025, 6, 1)
_HALF_DAYS = HourlyDays({
    date(2026, 3, 2): ((Fraction(1, 2), Decimal("0.3")),),
    date(2026, 3, 3): ((Fraction(1, 2), Decimal("0.3")),),
})


def _leave(
    *days: int, average: Decimal = Decimal(8), born: date = _BORN
) -> HourlyParentalLeaveEvent:
    return HourlyParentalLeaveEvent(
        tuple(LeaveHours(date(2026, 3, d), average / 2) for d in days),
        born,
        ParentalLeaveTaken(0, 0, 0),
        average,
        protection_ended_on=date(2025, 9, 1),
    )


@pytest.mark.census("materiali-costruzione-lapidei-confapi")
def test_half_day_remaining_under_collective_cap() -> None:
    """With 89.5 of 90 days used, two four-hour days yield one half-day.

    At 2400/30 + 2400/360 = 86.6667 per day, the 50%-less-30%
    supplement for a single half-day is 86.6667 * 0.20 / 2 = 8.67.
    """
    leave = HourlyParentalLeaveEvent(
        (
            LeaveHours(date(2026, 3, 2), Decimal(4)),
            LeaveHours(date(2026, 3, 3), Decimal(4)),
        ),
        date(2022, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(8),
        parental_base_pay=InpsSicknessBase(Decimal(2400), Decimal(0)),
        topped_up_days_before=Decimal("89.5"),
    )
    work_rules = load_ccnl("materiali-costruzione-lapidei-confapi").work_rules
    assert work_rules is not None
    assert work_rules.insured_absence is not None
    rule = work_rules.insured_absence.parental
    assert hourly_top_up(
        leave,
        _HALF_DAYS,
        (date(2026, 3, 1), date(2026, 3, 31)),
        Decimal(2400) / 30 + Decimal(2400) / 360,
        rule,
        Decimal("0.3"),
        cast("MonthPay", SimpleNamespace(monthly=Decimal(2400))),
    ) == (Decimal("8.67"), Decimal("0.5"))


def test_standard_only_supplement_excludes_single_parent() -> None:
    """The 50% rule excludes enhanced statutory months of a sole parent."""
    leave = replace(_leave(2, 3), single_parent=True, topped_up_days_before=Decimal(0))
    work_rules = load_ccnl("materiali-costruzione-lapidei-confapi").work_rules
    assert work_rules is not None
    assert work_rules.insured_absence is not None
    assert hourly_top_up(
        leave,
        _HALF_DAYS,
        (date(2026, 3, 1), date(2026, 3, 31)),
        Decimal(100),
        work_rules.insured_absence.parental,
        Decimal("0.3"),
        cast("MonthPay", SimpleNamespace(monthly=Decimal(2400))),
    ) == (Decimal(0), Decimal(0))
