"""Signed base PDF pp. 50-51 and 59, Arts. 23 and 28.

At level I each biennium adds EUR 10.33 monthly, up to five increments
(EUR 51.65). At level Q the function allowance is EUR 50 monthly;
the wage for January 2026 therefore rises from EUR 2,498.70 to
EUR 2,547.83 before any individual increments.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_five_biennia_and_signed_level_amounts() -> None:
    """Art. 23, PDF pp. 50-51: I 10.33, H 11.88, Q 20.14."""
    rule = load_ccnl(
        "gomma-plastica-federazione-gomma-plastica"
    ).parameters.seniority_increments
    assert rule is not None
    assert rule.cadence_months == 24
    assert rule.maximum_count == 5
    for level, amount in (("I", "10.33"), ("H", "11.88"), ("Q", "20.14")):
        assert rule.amount_by_level[level].value_at(date(2026, 1, 1)) == Decimal(amount)
    assert Decimal("10.33") * 5 == Decimal("51.65")


def test_quadro_monthly_function_allowance() -> None:
    """Art. 28 c. 5, PDF p. 59: Q receives EUR 50 every month."""
    ccnl = load_ccnl("gomma-plastica-federazione-gomma-plastica")
    quadro = next(level for level in ccnl.levels if level.code == "Q")
    allowance = next(item for item in quadro.fixed_allowances if item.code == "IND_FUN")
    assert allowance.monthly.value_at(date(2026, 1, 1)) == Decimal("50.00")
    assert quadro.base_salary.value_at(date(2026, 1, 1)) + Decimal("50.00") == Decimal(
        "2547.83"
    )
    assert all(
        item.code != "IND_FUN"
        for level in ccnl.levels
        if level.code != "Q"
        for item in level.fixed_allowances
    )
