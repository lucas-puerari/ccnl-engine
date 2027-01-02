"""National holidays: fixed days, Easter Monday and the first year a day holds."""

from __future__ import annotations

from datetime import date
from typing import Any

import pytest
from pydantic import ValidationError

from italian_payroll_engine.calendar.holiday.models import (
    NationalHoliday,
    NationalHolidays,
    easter_sunday,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_PROV = {
    "status": "derived",
    "location": {
        "section": "Art. 2",
        "source_document": {
            "document_id": "legge-260-1949",
            "title": "L. 260/1949",
            "kind": "legge",
        },
    },
}


def _list(*holidays: dict[str, Any]) -> NationalHolidays:
    return NationalHolidays.model_validate({"schema_version": 1, "holidays": holidays})


def _day(day: str, valid_from: str | None = None) -> dict[str, Any]:
    entry: dict[str, Any] = {"day": day, "name": day, "provenance": _PROV}
    if valid_from is not None:
        entry["valid_from"] = valid_from
    return entry


@pytest.mark.parametrize(
    ("year", "sunday"),
    [
        (1583, date(1583, 4, 10)),
        (1639, date(1639, 4, 24)),
        (1700, date(1700, 4, 11)),
        (1707, date(1707, 4, 24)),
        (1818, date(1818, 3, 22)),
        (1900, date(1900, 4, 15)),
        (1954, date(1954, 4, 18)),
        (1981, date(1981, 4, 19)),
        (2024, date(2024, 3, 31)),
        (2026, date(2026, 4, 5)),
        (2027, date(2027, 3, 28)),
        (2049, date(2049, 4, 18)),
        (2076, date(2076, 4, 19)),
        (2100, date(2100, 3, 28)),
        (2200, date(2200, 4, 6)),
        (2400, date(2400, 4, 16)),
        (2500, date(2500, 4, 18)),
        (3000, date(3000, 4, 13)),
        (3165, date(3165, 4, 18)),
        (4000, date(4000, 4, 9)),
    ],
)
def test_easter_sunday(year: int, sunday: date) -> None:
    """The Gregorian Easter of known years."""
    assert easter_sunday(year) == sunday


def test_a_year_holds_its_fixed_days_and_easter_monday() -> None:
    """A fixed day and the Monday after Easter."""
    holidays = _list(_day("04-25"), _day("easter_monday"))

    assert holidays.in_year(2026) == {date(2026, 4, 25), date(2026, 4, 6)}
    assert holidays.is_holiday(date(2026, 4, 6))
    assert not holidays.is_holiday(date(2026, 4, 7))


def test_a_day_holds_from_its_first_date() -> None:
    """4 October is a holiday from 2026 (L. 151/2025)."""
    holidays = _list(_day("10-04", "2026-01-01"))

    assert holidays.in_year(2025) == frozenset()
    assert holidays.in_year(2026) == {date(2026, 10, 4)}
    assert _list(_day("10-04", "2026-10-04")).in_year(2026) == {date(2026, 10, 4)}


def test_between_includes_the_last_supported_year() -> None:
    """The inclusive range must not try to construct a year beyond 9999."""
    holidays = _list(_day("12-25"))

    assert holidays.between(date(9999, 1, 1), date.max) == {date(9999, 12, 25)}


@pytest.mark.parametrize(
    ("days", "match"),
    [
        ((_day("13-01"),), "neither MM-DD"),
        ((_day("01-01"), _day("01-01")), "list a day twice"),
        ((), "at least 1"),
    ],
)
def test_a_malformed_list_is_rejected(
    days: tuple[dict[str, Any], ...], match: str
) -> None:
    """Days are well formed and unique, and the list is not empty."""
    with pytest.raises(ValidationError, match=match):
        _list(*days)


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
