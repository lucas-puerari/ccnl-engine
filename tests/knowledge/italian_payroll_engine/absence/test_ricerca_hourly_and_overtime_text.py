"""Research bodies, signed 2019-2021 agreement art. 132(8), PDF p. 159.

Six hours make one parental day; three hours on each of two days therefore
consume one day of the first thirty days paid in full, without reducing the
monthly salary of EUR 2,170.13. The older research part-time clause, art.
19(14), collection p. 61, permits overtime beyond ordinary hours.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveTaken
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.fact.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.events import HourlyParentalLeaveEvent
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.working_time.inputs import OvertimeEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("enti-ricerca-aran")


def test_parental_six_hours_keep_first_month_whole() -> None:
    """Art. 132(8), p. 159: 3 + 3 = 6 hours = one paid parental day."""
    rule = load_ccnl("enti-ricerca-aran").work_rules
    assert rule is not None
    assert rule.parental_hourly is not None
    assert rule.parental_hourly.day_hours == Decimal(6)
    assert rule.parental_hourly.part_time_scaled is True
    event = HourlyParentalLeaveEvent(
        (
            LeaveHours(date(2026, 3, 2), Decimal(3)),
            LeaveHours(date(2026, 3, 3), Decimal(3)),
        ),
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(6),
        protection_ended_on=date(2025, 9, 1),
        topped_up_days_before=Decimal(0),
        local_hourly_agreement=False,
    )
    result = commercio_run(
        event,
        ccnl_id="enti-ricerca-aran",
        level_code="VI",
        category=WorkerCategory.IMPIEGATO,
    )
    assert result.period_gross == Decimal("2170.13")
    assert "public_leave_hours_paid_whole" in {issue.code for issue in result.issues}


def test_parental_part_time_scales_day_to_three_hours() -> None:
    """Art. 132(8), p. 159: 18/36 x 6 = 3 hours per parental day.

    Two 1.5-hour absences therefore keep half of EUR 2,170.13, rounded to
    EUR 1,085.07 gross for the month of the first thirty paid days.
    """
    event = HourlyParentalLeaveEvent(
        (
            LeaveHours(date(2026, 3, 2), Decimal("1.5")),
            LeaveHours(date(2026, 3, 3), Decimal("1.5")),
        ),
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(3),
        topped_up_days_before=Decimal(0),
        local_hourly_agreement=False,
    )
    result = commercio_run(
        event,
        ccnl_id="enti-ricerca-aran",
        level_code="VI",
        category=WorkerCategory.IMPIEGATO,
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert result.period_gross == Decimal("1085.07")
    assert "public_leave_hours_paid_whole" in {issue.code for issue in result.issues}


def test_vertical_part_time_overtime_uses_employer_rate() -> None:
    """Art. 19(14), collection p. 61: two hours at EUR 20 = EUR 40."""
    result = commercio_run(
        OvertimeEvent(
            date(2026, 3, 10),
            Decimal(2),
            hourly_rate=Decimal(20),
            multiplier=Decimal(1),
        ),
        ccnl_id="enti-ricerca-aran",
        level_code="VI",
        category=WorkerCategory.IMPIEGATO,
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
        work_pattern=WorkPattern(
            weekday_hours=(
                Decimal(6),
                Decimal(6),
                Decimal(6),
                Decimal(0),
                Decimal(0),
                Decimal(0),
                Decimal(0),
            )
        ),
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "overtime_earning"
    ] == [Decimal(40)]
