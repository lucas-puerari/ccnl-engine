"""Holiday lists after sector and shift filters."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.compensation.sunday_holiday.models import (
    AddedHolidays,
    SundayHolidayPay,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_RULE = SundayHolidayPay(
    holidays=("04-25", "11-01"),
    provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
)


@pytest.mark.parametrize(
    ("sector", "restricted", "expected"),
    [
        (None, True, ("04-25", "11-01")),
        ("listed", True, ("04-25", "11-01")),
        ("other", True, ("04-25",)),
        ("other", False, ("04-25", "11-01")),
    ],
)
def test_a_missing_sector_keeps_the_quota_but_an_ineligible_sector_does_not(
    sector: str | None, restricted: bool, expected: tuple[str, ...]
) -> None:
    """The November holiday is restricted; April 25 is never removed."""
    rule = _RULE.model_copy(
        update={"subsector_only_holidays": {"11-01": ("listed",)} if restricted else {}}
    )
    selected = rule.for_subsector(sector)
    assert selected.holidays == expected
    if sector is None or not restricted:
        assert selected is rule


def test_shift_retains_the_statutory_day_but_no_added_holiday() -> None:
    """A shift worker keeps April 25 only, even after an addition takes effect."""
    day = date(2026, 10, 4)
    rule = _RULE.model_copy(
        update={
            "statutory_only_roles": ("shift",),
            "added_from": (AddedHolidays(valid_from=day, holidays=("10-04",)),),
        }
    )
    assert rule.for_roles(None) is rule
    assert rule.for_roles(frozenset({"other"})) is rule
    assert rule.holidays_on(day) == frozenset({"04-25", "10-04", "11-01"})
    assert rule.for_roles(frozenset({"shift"})).holidays_on(day) == frozenset({"04-25"})


def test_shift_drops_the_sunday_list_of_the_clause_too() -> None:
    """1 November 2026 is a Sunday the law does not pay a shift worker for."""
    rule = _RULE.model_copy(
        update={"statutory_only_roles": ("shift",), "sunday_paid": ("11-01",)}
    )
    sunday = date(2026, 11, 1)
    assert rule.holidays_on(sunday) == frozenset({"11-01"})
    shift = rule.for_roles(frozenset({"shift"}))
    assert shift.holidays_on(sunday) == frozenset({"04-25"})
