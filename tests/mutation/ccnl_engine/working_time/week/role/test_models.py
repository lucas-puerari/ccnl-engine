"""The share of the pay a longer week of a role has."""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.working_time.week.role.models import RoleWeek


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
