"""AIOP/ARIS Arts. 22, 61 and 65: payment by hours and qualifying days."""

from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.inputs import AnnualAttendance, WeeklyHours, WorkPattern
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")
_CCNL = "sanita-privata-aiop-aris"


def _half_time(vertical: bool) -> WorkPattern:
    """Build a regular 18-hour week.

    Returns:
        Six three-hour days or three six-hour days, Monday first.
    """
    return WorkPattern(
        tuple(
            map(Decimal, (6, 6, 6, 0, 0, 0, 0) if vertical else (3, 3, 3, 3, 3, 3, 0))
        )
    )


@pytest.mark.parametrize("vertical", [False, True], ids=["horizontal", "vertical"])
def test_july_award_uses_the_work_pattern(vertical: bool) -> None:
    """258 short days or 129 whole days both earn half of EUR 450."""
    days = 129 if vertical else 258
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="D",
        month=7,
        facts=PeriodFacts(
            annual_attendance=AnnualAttendance(worked_days=days - 2, protected_days=2)
        ),
        work_pattern=_half_time(vertical),
        full_time_week_days=6,
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert amounts(result, "attendance_award") == [Decimal("225.00")]


@pytest.mark.parametrize(
    ("vertical", "expected"),
    [(False, "1033.69"), (True, "1090.44")],
    ids=["horizontal", "vertical"],
)
def test_rotation_ward_and_home_pay_per_actual_day(
    vertical: bool, expected: str
) -> None:
    """D half salary 976.94 plus ten days at (2.06 + 4.13 + 5.16) at half/full rates."""
    # Rotations use the ordinary count; wards and home care have their own.
    roles = frozenset({
        "two_shift_scheduled_operator_a_ds",
        "intensive_or_procedure_eligible",
        "home_care_upper_band",
    })
    facts = PeriodFacts(
        presence_days=10,
        qualifying_presence_days={
            "INTENSIVE_OR_PROCEDURE_DAY": Decimal(10),
            "HOME_CARE_UPPER_DAY": Decimal(10),
        },
    )
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="D",
        roles=roles,
        facts=facts,
        work_pattern=_half_time(vertical),
        full_time_week_days=6,
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert result.period_gross == Decimal(expected)
