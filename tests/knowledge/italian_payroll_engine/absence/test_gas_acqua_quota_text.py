"""Gas-acqua Arts. 23 and 35: hourly divisor and daily quota."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import Permanent, WeeklyHours
from tests.knowledge.italian_payroll_engine.support import regular_period

_AGREEMENT = "gas-acqua-utilitalia"
_DAY = date(2026, 7, 7)
pytestmark = pytest.mark.census("gas-acqua-utilitalia")


def test_art_35_hourly_absence() -> None:
    """July level 5: (EUR 2,504.52 less EDR EUR 10.33) / 167 = EUR 14.94."""
    result = regular_period(
        ccnl_id=_AGREEMENT,
        level_code="5",
        month=7,
        events=(AbsenceEvent(_DAY, Decimal(1)),),
    )
    assert result.unpaid_absence_deduction == Decimal("14.94")


def test_daily_quota_needs_the_days_of_the_week() -> None:
    """EUR 2,494.19 / 167 x 38 / 5 = EUR 113.51 for a day of a five-day week."""
    worker = Employment(
        ccnl_id=_AGREEMENT,
        level_code="5",
        contract_type=Permanent(),
        roles=frozenset(),
    )
    day = AbsenceEvent(_DAY, Decimal("7.6"), working_days=1)
    with pytest.raises(InvalidInputError, match="five- or six-day week is required"):
        regular_period(employment=worker, month=7, events=(day,))
    stated = replace(
        worker,
        weekly_hours=WeeklyHours(Decimal(38)),
        full_time_weekly_hours=WeeklyHours(Decimal(38)),
        full_time_week_days=5,
    )
    result = regular_period(employment=stated, month=7, events=(day,))
    assert result.unpaid_absence_deduction == Decimal("113.51")
