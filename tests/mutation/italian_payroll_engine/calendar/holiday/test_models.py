"""The days a national holiday may be, each listed once."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.calendar.holiday.models import (
    NationalHoliday,
    NationalHolidays,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_PROVENANCE = RuleProvenance(status=ProvenanceStatus.ASSUMED)


def _holiday(day: str) -> NationalHoliday:
    return NationalHoliday(day=day, name="a day", provenance=_PROVENANCE)


@pytest.mark.parametrize("day", ["12-25", "easter_monday"])
def test_a_month_and_day_or_easter_monday_is_a_holiday(day: str) -> None:
    """The two forms the list takes."""
    assert _holiday(day).day == day


@pytest.mark.parametrize("day", ["25-12", "12-32", "easter", "2026-12-25"])
def test_any_other_day_is_refused(day: str) -> None:
    """No month 25, no day 32, no other movable feast, no year."""
    with pytest.raises(ValidationError) as caught:
        _holiday(day)

    (error,) = caught.value.errors()
    assert error["loc"] == ("day",)


def test_a_day_listed_twice_is_refused() -> None:
    """One holiday for each day."""
    first, second = _holiday("12-25"), _holiday("12-26")

    assert (
        len(NationalHolidays(schema_version=1, holidays=(first, second)).holidays) == 2
    )
    with pytest.raises(ValidationError, match="a day twice"):
        NationalHolidays(schema_version=1, holidays=(first, first))
