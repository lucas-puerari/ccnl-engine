"""Separate sector tables and career ranks in the pay ladders."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.ladder.rules import (
    level_below,
    levels_for,
    pay_ladders,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.models import Level

_DAY = date(2026, 1, 1)


def _salary(amount: int) -> TimeSeries:
    """Build a synthetic salary series.

    Returns:
        The flat amount in force from January 1 onward.
    """
    return TimeSeries(
        periods=(
            ValidityPeriod(valid_from=_DAY, valid_until=None, value=Decimal(amount)),
        )
    )


@pytest.fixture
def levels() -> tuple[Level, ...]:
    """Build differently scoped grades from one base model.

    Returns:
        Unsorted grades with one sector override and a career ladder.
    """
    base = load_ccnl("commercio-confcommercio").level_by_code("4")
    common = base.model_copy(
        update={"code": "common", "order": 1, "base_salary": _salary(1000)}
    )
    restricted = base.model_copy(
        update={
            "code": "restricted",
            "order": 2,
            "base_salary": _salary(1200),
            "subsectors": ("trade",),
            "default_subsector": "trade",
        }
    )
    switched = base.model_copy(
        update={
            "code": "switched",
            "order": 3,
            "base_salary": _salary(1400),
            "base_salary_by_subsector": {"trade": _salary(1500)},
        }
    )
    career = base.model_copy(
        update={
            "code": "career",
            "order": 1,
            "ladder": "sales",
            "base_salary": _salary(1300),
        }
    )
    return switched, career, restricted, common


def test_sector_only_levels_and_sector_rates_build_one_sorted_ladder(
    levels: tuple[Level, ...],
) -> None:
    """Trade retains 1200 and substitutes 1500 for the common grade's 1400."""
    result = pay_ladders(levels)
    assert {
        key: [(lv.code, lv.base_salary.value_at(_DAY)) for lv in ladder]
        for key, ladder in result.items()
    } == {
        None: [("common", Decimal(1000)), ("switched", Decimal(1400))],
        "trade": [("restricted", Decimal(1200)), ("switched", Decimal(1500))],
        "ladder:sales": [("career", Decimal(1300))],
    }


@pytest.mark.parametrize(
    ("sector", "expected"),
    [
        (None, ("switched", "career", "restricted", "common")),
        ("trade", ("switched", "career", "restricted", "common")),
        ("other", ("switched", "career", "common")),
    ],
)
def test_default_sector_applies_only_when_unstated(
    levels: tuple[Level, ...], sector: str | None, expected: tuple[str, ...]
) -> None:
    """The restricted grade is available in trade but not another sector."""
    assert tuple(lv.code for lv in levels_for(levels, sector)) == expected


def test_scoped_ladder_never_uses_another_career_and_does_not_clamp_by_default(
    levels: tuple[Level, ...],
) -> None:
    """A one-rank drop from 1400 reaches 1200, while sales has no lower rank."""
    switched, career, restricted, _common = levels
    assert level_below(levels, switched, 1) is restricted
    with pytest.raises(ValueError, match="no level 1 below"):
        level_below(levels, career, 1)
    assert level_below(levels, career, 1, clamp=True) is career
