"""Hand oracle: the art. 50 increments of each Tessile PMI sub-sector.

CCNL 2013, PDF pp. 64-68: tessile four biennial increments (level 8
12.9114), calzature four biennial and a fifth after four more years (level
6 9.94), pelli e cuoio four (4S 8.65), occhiali, penne and giocattoli five
(4S as level 4).
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.seniority.models import SeniorityIncrements
from italian_payroll_engine.seniority.rules import (
    _resolve_seniority_count,
    _seniority_amount,
)

_CCNL = load_ccnl("tessile-pmi-uniontessile")
_DAY = date(2026, 3, 1)


def _rules(subsector: str | None) -> SeniorityIncrements:
    if subsector is None:
        return _CCNL.parameters.seniority_increments
    return _CCNL.parameters.seniority_increments_by_subsector[subsector]


def _monthly(subsector: str | None, level: str, months: int) -> Decimal:
    rules = _rules(subsector)
    count = _resolve_seniority_count(rules, level, None, months)
    return _seniority_amount(
        rules,
        level,
        count,
        _DAY,
        worker_category=None,
        is_apprentice=False,
        seniority_months=months,
    )


@pytest.mark.census("tessile-pmi-uniontessile")
@pytest.mark.parametrize(
    ("subsector", "level", "months", "amount"),
    [
        (None, "8", 96, "51.65"),  # 4 x 12.9114 = 51.6456
        (None, "8", 120, "51.65"),  # still four
        (None, "2bis", 24, "7.75"),  # the amount of level 3, 7.7468
        (None, "3bis", 24, "8.26"),  # the amount of level 4, 8.2633
        ("calzature", "6", 96, "39.76"),  # 4 x 9.94
        ("calzature", "6", 143, "39.76"),  # the fifth not yet
        ("calzature", "6", 144, "49.70"),  # 5 x 9.94 after twelve years
        ("calzature", "2bis", 24, "7.98"),
        ("pelli_cuoio", "4s", 120, "34.60"),  # 4 x 8.65
        ("occhiali", "4s", 120, "41.30"),  # 5 x 8.26
        ("penne", "4s", 48, "15.78"),  # 2 x 7.89
        ("giocattoli", "7", 240, "64.30"),  # 5 x 12.86
    ],
)
def test_sub_sector_increments(
    subsector: str | None, level: str, months: int, amount: str
) -> None:
    """Each sub-sector its own amounts and maximum."""
    assert _monthly(subsector, level, months) == Decimal(amount)


def test_matured_increments_are_kept_on_promotion() -> None:
    """Every table keeps the matured amounts in cifra."""
    for rules in (
        _rules(None),
        *_CCNL.parameters.seniority_increments_by_subsector.values(),
    ):
        assert rules.on_promotion is not None
        assert rules.on_promotion.kept_fixed


def test_penne_table_and_parental_clause() -> None:
    """Penne 4S 2.036,76 in 2026; the leave by the hour regulated by the CCNL."""
    level = _CCNL.level_by_code("4s")
    assert level.base_salary_by_subsector["penne"].value_at(_DAY) == Decimal("2036.76")
    assert "penne" in level.subsectors
    work = _CCNL.work_rules
    assert work is not None
    assert work.parental_hourly is not None
    assert work.parental_hourly.regulated
    assert work.absence_rules is not None
    assert work.absence_rules.daily_divisor_method == "by_month_hours"
