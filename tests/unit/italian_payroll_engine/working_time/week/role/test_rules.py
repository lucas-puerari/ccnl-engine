"""The CCNL of a discontinuous worker on a longer week (Chimica affini PMI)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.working_time.week.role.rules import (
    role_week_of,
    with_role_week,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.working_time.models import TimeSupplements

_DAY = date(2026, 9, 1)
_48 = WeeklyHours(Decimal(48))
_ROLE = frozenset({"discontinuo", "maneggio_denaro"})


def _ccnl() -> CCNL:
    return load_ccnl("chimica-affini-pmi-unionchimica")


def _supplements(ccnl: CCNL) -> TimeSupplements:
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.time_supplements is not None
    return ccnl.work_rules.time_supplements


@pytest.mark.census("chimica-affini-pmi-unionchimica")
def test_the_pay_and_the_divisor_follow_the_hours() -> None:
    """48 / 37.5 of 1,830.43, of 11.88 and of 175; the other elements stay."""
    before = _ccnl()
    after = with_role_week(before, _48, _ROLE)
    level = after.level_by_code("B")

    assert level.base_salary.value_at(_DAY) == Decimal("2342.95")
    assert level.fixed_allowances == before.level_by_code("B").fixed_allowances
    increments = after.parameters.seniority_increments.amount_by_level["B"]
    assert increments.value_at(_DAY) == Decimal("15.21")
    divisor = after.parameters.hourly_divisor
    assert divisor.value_at(_DAY) == Decimal(224)
    week = _supplements(before).role_week
    assert week is not None
    assert {p.provenance for p in divisor.periods} == {week.provenance}


@pytest.mark.census("chimica-affini-pmi-unionchimica")
def test_the_overtime_has_the_bands_of_the_longer_week() -> None:
    """Those of a weekday in place of the 10% and 30%; the night ones stay."""
    after = _supplements(with_role_week(_ccnl(), _48, _ROLE))

    assert after.hourly_divisor_weekly_hours == Decimal(48)
    weekday = [b.code for b in after.overtime_bands if "weekday" in b.applies_to_kinds]
    assert weekday == [
        "OT_DISCONTINUI",
        "OT_DISCONTINUI_48",
        "OT_DISCONTINUI_60",
        "OT_DISCONTINUI_10_GIORNO",
    ]
    assert "OT_NOTTURNO" in {b.code for b in after.overtime_bands}


@pytest.mark.parametrize(
    ("hours", "roles"),
    [
        (None, _ROLE),
        (WeeklyHours(Decimal("37.5")), _ROLE),
        (_48, frozenset({"maneggio_denaro"})),
    ],
    ids=["week-not-stated", "week-of-the-others", "another-role"],
)
def test_the_others_keep_the_month(
    hours: WeeklyHours | None, roles: frozenset[str]
) -> None:
    """Nothing changes without a longer week of the role."""
    ccnl = _ccnl()

    assert with_role_week(ccnl, hours, roles) is ccnl


def test_a_ccnl_without_the_clause_is_left_as_it_is() -> None:
    """Commercio names the weeks one by one."""
    ccnl = load_ccnl("commercio-confcommercio")

    assert with_role_week(ccnl, _48, _ROLE) is ccnl


def _starts(hours: str, subsector: str | None) -> dict[str, tuple[Decimal | None, str]]:
    week = WeeklyHours(Decimal(hours))
    bands = _supplements(with_role_week(_ccnl(), week, _ROLE, subsector)).overtime_bands
    return {
        b.code: (b.hour_threshold_per_week, b.description)
        for b in bands
        if b.code.startswith("OT_DISCONTINUI")
    }


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize("hours", ["38", "45"])
def test_a_tannery_pays_the_premium_sooner_up_to_a_week_of_45(hours: str) -> None:
    """From 45 and 54 hours in place of 48 and 60, said in the band; the rest stays."""
    general, own = _starts(hours, "chimica"), _starts(hours, "concia")

    assert {code: start for code, (start, _) in own.items()} == {
        "OT_DISCONTINUI": None,
        "OT_DISCONTINUI_48": Decimal(45),
        "OT_DISCONTINUI_60": Decimal(54),
        "OT_DISCONTINUI_10_GIORNO": None,
    }
    assert own["OT_DISCONTINUI"] == general["OT_DISCONTINUI"]
    assert own["OT_DISCONTINUI_60"][1] == (
        f"{general['OT_DISCONTINUI_60'][1]} (from 54 in this sub-sector)"
    )


@pytest.mark.parametrize(
    ("hours", "subsector"), [("45.5", "concia"), ("48", "concia"), ("45", None)]
)
def test_the_bands_of_the_others_stay(hours: str, subsector: str | None) -> None:
    """Past 45 hours, or in another firm."""
    assert _starts(hours, subsector) == _starts(hours, "chimica")


@pytest.mark.census("tessile-smi")
def test_housed_custodian_has_the_longer_role_week() -> None:
    """The textile divisor follows the custodian's 48-hour week over 40."""
    ccnl = load_ccnl("tessile-smi")

    after = with_role_week(ccnl, _48, {"discontinuous_with_lodging"})

    assert after.parameters.hourly_divisor.value_at(_DAY) == Decimal("207.6")


def test_a_ccnl_without_the_clause_has_no_role_week() -> None:
    """The Federmeccanica has supplements and no such week."""
    assert role_week_of(load_ccnl("metalmeccanico-federmeccanica")) is None
    assert role_week_of(_ccnl().model_copy(update={"work_rules": None})) is None
