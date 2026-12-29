"""Lapidei industria art. 10: a day of absence at the hourly quota of 174.

A monthly pay of 2,019.40 (D: 1,492.31 + contingenza 516.76 + EDR 10.33):
8 hours of unpaid absence are 2,019.40 x 8 / 174 = 92.846 -> 92.85.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.policies import resolve_absence
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms


@pytest.mark.census("lapidei-industria")
def test_a_day_of_absence_is_eight_hours_at_174() -> None:
    """The hours of the day at the monthly pay over 174."""
    ccnl = load_ccnl("lapidei-industria")
    chain = MonthlyPayChain(
        base=Decimal("2019.40"), seniority=Decimal(0), allowances=()
    )
    terms = HourlyTerms(ccnl=ccnl, chain=chain, level_code="D")
    quota = resolve_absence(AbsenceEvent(date(2026, 3, 16), Decimal(8)), terms)
    assert quota.amount == Decimal("92.85")
    assert quota.divisor == Decimal(174)
    rules = ccnl.work_rules
    assert rules is not None
    assert rules.absence_rules is not None
    assert rules.absence_rules.daily_hours == Decimal(8)
