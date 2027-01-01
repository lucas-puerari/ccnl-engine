"""Stated pay hours are not inferred calendar hours."""

from decimal import Decimal

from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis


def test_hours_paid_do_not_claim_that_a_calendar_was_counted() -> None:
    """The caller's 160 worked hours and eight holiday hours price pay, not a calendar."""
    basis = HourlyBasis(Decimal(160), Decimal(173), Decimal(8))

    assert basis.counted_hours is None
    assert (basis.hours, basis.holiday_hours) == (Decimal(160), Decimal(8))
