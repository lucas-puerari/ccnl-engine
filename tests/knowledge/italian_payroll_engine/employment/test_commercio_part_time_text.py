"""Commercio Confcommercio arts. 88-100, the part-time worker (2026 text).

- art. 88 (PDF p. 94): pay in proportion to the agreed hours;
- art. 91 (PDF p. 95): the hourly quota is the full-time monthly pay over
  the divisor of art. 215 (168);
- art. 92 (PDF p. 95): a holiday on a Sunday adds the daily quota of the
  part-time monthly pay (art. 90: over 26);
- art. 100 (PDF p. 98): the notice has the full-time length, in calendar
  days, from the 1st or the 16th of the month, whatever the hours.

Level IV (paga base 1,257.46 + contingenza 524.22 = 1,781.68), 20 of 40
hours, hired 1 January 2025: half of each element.  Two supplementary
hours on 10 March 2026: 2 x 1.35 x 1,781.68 / 168 = 28.63.  1 November
2026, a Sunday holiday, counted twice by the engine as for the full-time
worker: 2 x 908.34 / 26 = 69.87.
"""

from __future__ import annotations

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
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)

_CCNL = "commercio-confcommercio"
_HIRED = date(2025, 1, 1)
_WORK = load_ccnl(_CCNL).work_rules
_NOTICE = None if _WORK is None else _WORK.notice


def _earnings(month: int, events: tuple[OvertimeEvent, ...] = ()) -> list[Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                weekly_hours=WeeklyHours(Decimal(20)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )
    return [i.amount for i in result.pay_items if type(i).__name__.endswith("Earning")]


@pytest.mark.census("commercio-confcommercio")
def test_pay_and_hourly_quota_of_arts_88_and_91() -> None:
    """Half the monthly pay; the hourly quota on the full-time pay."""
    supplementary = OvertimeEvent(
        date(2026, 3, 10), Decimal(2), kind=OvertimeKind.SUPPLEMENTARY
    )

    assert _earnings(3, (supplementary,)) == [
        Decimal("628.73"),
        Decimal("262.11"),
        Decimal("28.63"),
    ]


@pytest.mark.census("commercio-confcommercio")
def test_sunday_holiday_of_art_92() -> None:
    """November 2026: paga base with the seniority step, then the holiday."""
    assert _earnings(11) == [
        Decimal("646.23"),
        Decimal("262.11"),
        Decimal("69.87"),
    ]


@pytest.mark.census("commercio-confcommercio")
def test_notice_of_art_100() -> None:
    """Calendar days from the 1st or the 16th; no band reads the hours."""
    assert _NOTICE is not None
    assert _NOTICE.starts == "first_or_sixteenth"
    assert all(
        b.weekly_hours_from is None
        and b.weekly_hours_below is None
        and not b.working_days
        for b in _NOTICE.bands
    )
