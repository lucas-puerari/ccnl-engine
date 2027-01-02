"""The national holidays a holiday target in a sickness covers."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.sickness.holiday.models import SicknessHoliday
from italian_payroll_engine.sickness.holiday.rules import (
    covered_holidays,
    covered_target_holidays,
    gross_holiday_boundary,
)

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.models import SicknessRules


def _rules(excluded: tuple[str, ...] | None) -> SicknessRules:
    holiday = (
        None
        if excluded is None
        else SimpleNamespace(
            excluded_days=excluded,
            includes_patron_saint=False,
            includes_fourth_november=False,
        )
    )
    return cast("SicknessRules", SimpleNamespace(holiday=holiday))


def test_the_weekday_holidays_of_three_years() -> None:
    """2027 and the two years before; 4 October 2027 is a Monday."""
    days = covered_holidays(_rules(()), load_national_holidays(), 2027)
    assert date(2027, 10, 4) in days
    assert date(2025, 12, 8) in days
    assert date(2024, 12, 31) not in days
    target = SicknessHoliday(
        rate=Decimal(1), provenance=RuleProvenance(status=ProvenanceStatus.MISSING)
    )
    covered = covered_target_holidays(target, load_national_holidays(), 2027)
    assert date(2024, 12, 25) not in covered  # Wednesday, but three years back.
    assert date(2028, 5, 1) not in covered  # Monday, but in the following year.


def test_a_sunday_holiday_and_an_excluded_code_are_left_out() -> None:
    """1 November 2026 is a Sunday; 10-04 is not in the clause."""
    days = covered_holidays(_rules(("10-04",)), load_national_holidays(), 2027)
    assert date(2026, 11, 1) not in days
    assert date(2027, 10, 4) not in days
    assert date(2027, 11, 1) in days


def test_no_target_covers_nothing() -> None:
    """Without a holiday target the rule covers no day."""
    assert covered_holidays(_rules(None), load_national_holidays(), 2027) == frozenset()


@pytest.mark.parametrize(
    ("gross_basis", "day", "previous", "boundary"),
    [
        (True, date(2026, 5, 1), date(2026, 4, 30), True),
        (True, date(2026, 5, 2), date(2026, 5, 1), True),
        (True, date(2026, 5, 4), date(2026, 5, 3), False),
        (False, date(2026, 5, 1), date(2026, 4, 30), False),
        (None, date(2026, 5, 1), date(2026, 4, 30), False),
    ],
    ids=["entering", "leaving", "ordinary_days", "not_gross", "no_target"],
)
def test_only_gross_holiday_pay_splits_segments(
    gross_basis: bool | None, day: date, previous: date, boundary: bool
) -> None:
    """Split on either side of a gross holiday, not an ordinary day."""
    target = (
        None
        if gross_basis is None
        else SicknessHoliday(
            rate=Decimal(1),
            gross_basis=gross_basis,
            provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
        )
    )
    assert (
        gross_holiday_boundary(target, frozenset({date(2026, 5, 1)}), day, previous)
        is boundary
    )
