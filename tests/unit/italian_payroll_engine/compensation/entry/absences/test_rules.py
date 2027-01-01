"""Opening and current absence facts that affect effective service."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_EVEN, Decimal, localcontext

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.absences.rules import (
    entry_absence_days,
    known_absences,
    run_absences,
)
from italian_payroll_engine.events import AbsenceEvent, ExtraordinaryLeaveEvent
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req


def test_partial_absences_add_to_the_opening_hours_at_the_first_day_divisor() -> None:
    """2 imported + 3 + 4 run hours = 9; the 175.5 divisor gives 41/5 hours."""
    day = date(2026, 3, 10)
    request = _req(3, AbsenceEvent(day, Decimal(3)), AbsenceEvent(day, Decimal(4)))
    opening = request.opening_state
    request = replace(
        request,
        opening_state=replace(
            opening,
            accrual=replace(opening.accrual, entry_absence_hours=((day, Decimal(2)),)),
        ),
        weekly_hours=None,
        full_time_weekly_hours=None,
        full_time_week_days=5,
    )
    ccnl = load_ccnl("portieri-fabbricati-confedilizia")
    entry = ccnl.level_by_code("C4_PRIMO_IMPIEGO")
    divisor = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 3, 1),
                valid_until=date(2026, 3, 2),
                value=Decimal("175.5"),
            ),
            ValidityPeriod(
                valid_from=date(2026, 3, 2), valid_until=None, value=Decimal(130)
            ),
        )
    )
    entry = entry.model_copy(update={"hourly_divisor": divisor})
    with localcontext(rounding=ROUND_HALF_EVEN):
        actual = known_absences(request, ccnl, entry)
    assert (actual.hours, actual.daily_hours) == (((day, Decimal(9)),), Decimal("8.2"))
    assert entry_absence_days(request, entry, entry) == ((), ((day, Decimal(9)),))


def test_extraordinary_leave_counts_both_ends_of_a_multiday_span() -> None:
    """From February 28 through March 2 is three days, in both months."""
    first, last = date(2026, 2, 28), date(2026, 3, 2)
    assert run_absences((ExtraordinaryLeaveEvent(first, last),)) == {
        first,
        date(2026, 3, 1),
        last,
    }
