"""Marittimi, Sezione 15, art. 12: 16 August and the semifestive days.

"c) le seguenti Festività: [...] 16 agosto" and "5 - Qualora una delle
giornate semifestive cada di domenica, ai lavoratori è dovuto [...] un
importo pari a metà di una quota giornaliera" (PDF p. 13); on the five-day
week a Saturday counts too (c. 4).  In August 2026, 15 August is a Saturday
and 16 August a Sunday: two quotas of a 26th of the pay without the EAR.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.sunday_holiday.ccnl_days.rules import (
    GOOD_FRIDAY,
    clause_days,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.sunday_holiday.models import (
        SundayHolidayPay,
    )
_CCNL = "marittimi-industria-armatoriale"


def _ctx(year: int, month: int, *, saturday: bool) -> tuple[Any, SundayHolidayPay]:
    rules = load_ccnl(_CCNL).work_rules
    assert rules is not None
    assert rules.sunday_holidays is not None
    clause = rules.sunday_holidays.model_copy(update={"on_saturday": saturday})
    request = SimpleNamespace(
        period_id=SimpleNamespace(year=year, month=month),
        employment_period=None,
        weekly_rest_day=SimpleNamespace(number=6),
        weekly_rest_days=None,
    )
    return SimpleNamespace(request=request), clause


def test_the_half_days_on_a_sunday_or_a_saturday() -> None:
    """24 and 31 December 2028 are Sundays; 24 and 31 December 2033 Saturdays."""
    ctx, clause = _ctx(2028, 12, saturday=False)
    assert clause_days(ctx, clause, clause.half_days) == [
        date(2028, 12, 24),
        date(2028, 12, 31),
    ]
    ctx, clause = _ctx(2033, 12, saturday=True)
    assert clause_days(ctx, clause, clause.half_days) == [
        date(2033, 12, 24),
        date(2033, 12, 31),
    ]
    ctx, clause = _ctx(2033, 12, saturday=False)
    assert clause_days(ctx, clause, clause.half_days) == []


def test_good_friday_is_two_days_before_easter() -> None:
    """Good Friday never falls on a weekend; a clause without codes reads none."""
    ctx, clause = _ctx(2026, 4, saturday=True)
    assert clause_days(ctx, clause, (GOOD_FRIDAY,)) == []
    assert clause_days(ctx, None, (GOOD_FRIDAY,)) == []
    assert clause_days(ctx, clause, ()) == []
