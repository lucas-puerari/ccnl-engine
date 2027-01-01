"""Yearly permit hours by employer size and absorption."""

from decimal import Decimal

from italian_payroll_engine.leave.permit.models import (
    PermitHours,
    PermitRules,
    WeekAbsorption,
)
from italian_payroll_engine.leave.types import LeaveBucket


def test_largest_exceeded_headcount_tier_applies() -> None:
    """The highest exceeded threshold wins, regardless of tier order."""
    permit = PermitRules(
        bucket=LeaveBucket.ROL,
        annual_hours=(
            PermitHours(hours=Decimal(40)),
            PermitHours(hours=Decimal(60), headcount_above=10),
            PermitHours(hours=Decimal(80), headcount_above=20),
        ),
    )
    assert permit.hours_for(21) == Decimal(80)


def test_no_extra_hours_is_decimal_zero() -> None:
    """An empty extra-hours total remains a Decimal."""
    permit = PermitRules(
        bucket=LeaveBucket.ROL, annual_hours=(PermitHours(hours=Decimal(80)),)
    )
    extra = permit._extra_for(None, None, None, None)
    assert extra == Decimal(0)
    assert isinstance(extra, Decimal)


def test_subsector_absorption_replaces_default_absorption() -> None:
    """A named sub-sector absorbs its own hours instead of the default."""
    permit = PermitRules(
        bucket=LeaveBucket.ROL,
        annual_hours=(PermitHours(hours=Decimal(80)),),
        week_absorption=(
            WeekAbsorption(weekly_hours=Decimal(38), hours=Decimal(10)),
            WeekAbsorption(
                weekly_hours=Decimal(38), hours=Decimal(25), subsectors=("market",)
            ),
        ),
    )
    assert permit.hours_for(10, Decimal(38), subsector="market") == Decimal(55)
