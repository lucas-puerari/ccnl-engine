"""The share of the pay a longer week of a role has."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.working_time.week.role.models import RoleWeek


def _week() -> RoleWeek:
    work = load_ccnl("chimica-affini-pmi-unionchimica").work_rules
    assert work is not None
    assert work.time_supplements is not None
    assert work.time_supplements.role_week is not None
    return work.time_supplements.role_week


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("hours", "share"),
    [
        ("37.5", None),
        ("38", Decimal(76) / Decimal(75)),
        ("48", Decimal("1.28")),
        ("48.5", None),
    ],
)
def test_the_share_follows_the_hours_up_to_the_limit(
    hours: str, share: Decimal | None
) -> None:
    """Hours over 37.5, past them and not past 48."""
    assert _week().share(Decimal(hours)) == share


@pytest.mark.parametrize("limit", ["37", "37.5"])
def test_the_limit_is_past_the_week(limit: str) -> None:
    """No longer week below the limit is an error of the data."""
    week = _week()
    with pytest.raises(ValueError, match=f"longer than 37.5; got {limit}"):
        RoleWeek(
            role=week.role,
            weekly_hours=week.weekly_hours,
            up_to=Decimal(limit),
            provenance=week.provenance,
        )


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("hours", "subsector", "held"),
    [
        ("45", "concia", True),
        ("45.01", "concia", False),
        ("45", "chimica", False),
        ("45", None, False),
    ],
)
def test_the_lower_limit_is_of_its_sub_sector(
    hours: str, subsector: str | None, held: bool
) -> None:
    """45 and 54 hours for 48 and 60, up to a week of 45."""
    moved = {Decimal(48): Decimal(45), Decimal(60): Decimal(54)}

    assert _week().band_from(Decimal(hours), subsector) == (moved if held else {})


def test_a_clause_without_a_lower_limit_moves_nothing() -> None:
    """The general clause alone."""
    week = _week().model_copy(update={"lower": None})

    assert week.band_from(Decimal(45), "concia") == {}


@pytest.mark.parametrize("limit", ["37.5", "48"])
def test_the_lower_limit_is_between_the_two_weeks(limit: str) -> None:
    """One at the week of the others, or at the limit, is an error of the data."""
    week = _week()
    assert week.lower is not None
    lower = week.lower.model_copy(update={"up_to": Decimal(limit)})
    with pytest.raises(ValueError, match=r"a lower week is within 37\.5 and 48"):
        RoleWeek(
            role=week.role,
            weekly_hours=week.weekly_hours,
            up_to=week.up_to,
            lower=lower,
            provenance=week.provenance,
        )
