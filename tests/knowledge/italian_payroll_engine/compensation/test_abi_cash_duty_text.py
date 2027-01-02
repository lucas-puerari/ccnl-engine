"""Signed ABI Art. 38 c. 13 p. 97 and Art. 60 c. 12 p. 155."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


def _duty(
    *days: tuple[str, str] | None,
    level: str = "3A1",
    weekly_hours: WeeklyHours | None = None,
) -> Decimal:
    """Return cash risk above the identical noncash payroll run.

    Returns:
        The extra cash risk for the employer-certified desk days.
    """
    facts = PeriodFacts(
        cash_duty_days=tuple(
            (Decimal(hours), Decimal(day))
            for item in days
            if item is not None
            for hours, day in (item,)
        )
    )
    full_time = WeeklyHours(Decimal(37)) if weekly_hours is not None else None
    plain = commercio_run(
        ccnl_id="bancari-abi",
        level_code=level,
        facts=facts,
        weekly_hours=weekly_hours,
        full_time_weekly_hours=full_time,
    )
    assigned = commercio_run(
        ccnl_id="bancari-abi",
        level_code=level,
        facts=facts,
        roles=frozenset({"cash_duty_a_busy"}),
        weekly_hours=weekly_hours,
        full_time_weekly_hours=full_time,
    )
    return assigned.period_gross - plain.period_gross


@pytest.mark.parametrize(
    ("hours", "expected"),
    [("1", "1.69"), ("3", "1.69"), ("4", "2.25"), ("7.5", "5.77"), ("0", "0.00")],
)
def test_part_time_cash_duty_day(hours: str, expected: str) -> None:
    """Monthly EUR 126.62 / 30; floor 2/5 = 1.688266... euros.

    One hour: max(1/7.5, 2/5) = 2/5, EUR 1.69.
    Three hours: 3/7.5 = 2/5, EUR 1.69 exactly at the boundary.
    Four hours: 4/7.5, EUR 2.25; 7.5 hours: EUR 126.62 / 30 x 1.368 = EUR 5.77.
    No desk work: EUR 0, not the minimum.
    """
    assert _duty((hours, "7.5")) == Decimal(expected)


def test_four_desk_hours_cover_the_part_timers_whole_four_hour_day() -> None:
    """Signed ABI CCNL art. 38 c. 13 p. 97 and Annex 5 pp. 300-301.

    At EUR 126.62 monthly, the declared own-day basis gives
    EUR 126.62 / 30 x max(4/4, 2/5) = EUR 4.22, with no >5h uplift.
    A 37/5-hour full-time denominator would give EUR 2.28 (4/7.4).
    """
    assert _duty(("4", "4"), weekly_hours=WeeklyHours(Decimal(20))) == Decimal("4.22")


def test_unified_area_qualifying_duty_uses_the_same_floor() -> None:
    """One eligible desk hour: EUR 126.62 / 30 x 2/5 = EUR 1.69."""
    assert _duty(("1", "7.5"), level="1e2A") == Decimal("1.69")


def test_no_desk_duty_pays_nothing() -> None:
    """An explicit empty record means zero, not an inferred full shift."""
    assert _duty() == Decimal("0.00")


@pytest.mark.parametrize("duty", ["cash_duty_a_busy", "cash_duty_a_other"])
def test_monthly_cash_role_takes_precedence_over_the_duty_role(duty: str) -> None:
    """April: monthly 126.62, or daily 126.62 or 94.95 / 30 x 4/7.5."""
    deltas = []
    for roles in (
        (),
        ("cash_a_busy",),
        (duty,),
        ("cash_a_busy", duty),
    ):
        result = commercio_run(
            ccnl_id="bancari-abi",
            level_code="3A1",
            month=4,
            roles=frozenset(roles),
            facts=PeriodFacts(cash_duty_days=((Decimal(4), Decimal("7.5")),)),
        )
        deltas.append(result.period_gross)
    duty_only = "2.25" if duty.endswith("busy") else "1.69"
    assert [pay - deltas[0] for pay in deltas] == list(
        map(Decimal, ("0", "126.62", duty_only, "126.62"))
    )


def test_each_desk_day_has_its_own_floor() -> None:
    """One short and one long day pay EUR 1.69 + EUR 2.25 = EUR 3.94."""
    assert _duty(("1", "7.5"), ("4", "7.5")) == Decimal("3.94")
