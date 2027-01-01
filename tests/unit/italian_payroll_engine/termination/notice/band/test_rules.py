"""Boundaries that determine whether a notice band covers a worker."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.band.rules import applies, covers, fits

_DISMISSAL = TerminationCause.DISMISSAL


@pytest.mark.parametrize(
    ("hired_on", "expected"),
    [
        (date(2021, 7, 6), False),
        (date(2021, 7, 7), True),
        (date(2021, 12, 31), True),
        (date(2022, 1, 1), False),
        (None, False),
    ],
)
def test_hire_cohort_includes_its_first_and_last_days(
    hired_on: date | None, expected: bool
) -> None:
    """A dated cohort covers hires within its inclusive bounds."""
    band = NoticeBand(
        levels=("D",),
        causes=(_DISMISSAL,),
        months=1,
        hired_from=date(2021, 7, 7),
        hired_until=date(2021, 12, 31),
    )
    assert applies(band, "D", _DISMISSAL, None, hired_on) is expected


def test_exact_service_ceiling_is_covered_without_a_partial_month() -> None:
    """When no extra days are stated, five years is within a 60-month ceiling."""
    band = NoticeBand(levels=("D",), causes=(_DISMISSAL,), months=1, up_to_months=60)
    assert covers(band, 60)


@pytest.mark.parametrize(
    ("low", "below", "hours", "expected"),
    [
        (None, None, None, True),
        (None, 25, "24.5", True),
        (None, 25, "25", False),
        (25, None, "24.5", False),
        (25, None, "25", True),
        (25, 30, "30", False),
        (25, 30, None, False),
    ],
)
def test_weekly_hours_include_the_lower_but_not_the_upper_bound(
    low: int | None, below: int | None, hours: str | None, expected: bool
) -> None:
    """Missing hours fit only an unrestricted band; either bound may be open."""
    band = NoticeBand(
        levels=("D",),
        causes=(_DISMISSAL,),
        months=1,
        weekly_hours_from=low,
        weekly_hours_below=below,
    )
    assert fits(band, None if hours is None else Decimal(hours)) is expected
