"""Opening and current absence facts that affect effective service."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_EVEN, Decimal, localcontext

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.absences.rules import (
    entry_absence_days,
    entry_absences,
    known_absences,
    run_absences,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.events import AbsenceEvent, ExtraordinaryLeaveEvent
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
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


@pytest.mark.parametrize(
    ("hire", "level", "records"),
    [
        (date(2025, 9, 1), "C4_PRIMO_IMPIEGO", True),
        (date(2025, 8, 31), "C4_PRIMO_IMPIEGO", False),
        (date(2025, 8, 30), "C4_PRIMO_IMPIEGO", False),
        (date(2025, 9, 1), "C4", False),
    ],
)
def test_only_a_run_still_paying_the_entry_level_records_absences(
    hire: date, level: str, *, records: bool
) -> None:
    """Portieri step up if 12 effective months end by the last day of the run."""
    day = date(2026, 8, 17)
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(1)),
        period_id=PeriodId(2026, 8),
        payment_date=date(2026, 8, 27),
        ccnl_id="portieri-fabbricati-confedilizia",
        level_code=level,
        employment_period=EmploymentPeriod(hire),
        events=(AbsenceEvent(day, Decimal(2), hourly_rate=Decimal(8)),),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    assert entry_absences(ctx) == (((), ((day, Decimal(2)),)) if records else None)


def test_extraordinary_leave_counts_both_ends_of_a_multiday_span() -> None:
    """From February 28 through March 2 is three days, in both months."""
    first, last = date(2026, 2, 28), date(2026, 3, 2)
    assert run_absences((ExtraordinaryLeaveEvent(first, last),)) == {
        first,
        date(2026, 3, 1),
        last,
    }


def test_a_whole_day_off_is_not_also_counted_in_hours() -> None:
    """Two hours on the 17th and an unpaid whole 18th: one day, two hours."""
    hours, whole = date(2026, 8, 17), date(2026, 8, 18)
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(1)),
        period_id=PeriodId(2026, 8),
        payment_date=date(2026, 8, 27),
        ccnl_id="portieri-fabbricati-confedilizia",
        level_code="C4_PRIMO_IMPIEGO",
        employment_period=EmploymentPeriod(date(2025, 9, 1)),
        events=(
            AbsenceEvent(hours, Decimal(2), hourly_rate=Decimal(8)),
            AbsenceEvent(whole, Decimal(8), hourly_rate=Decimal(8), no_pay_due=True),
        ),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    assert entry_absences(ctx) == ((whole,), ((hours, Decimal(2)),))
