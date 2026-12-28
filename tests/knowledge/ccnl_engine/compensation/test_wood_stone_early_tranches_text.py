"""Art. 44, signed 2024 tables: first and second wage tranches."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


@pytest.mark.parametrize(
    ("grade", "sector", "prior", "march", "january"),
    [
        ("5", "lapidei", "1573.71", "1628.71", "1678.71"),
        ("D", "legno_pmi", "1505.71", "1560.71", "1610.71"),
        ("5", "lapidei_pmi", "1584.71", "1639.71", "1689.71"),
    ],
)
def test_first_and_second_tranches(
    grade: str, sector: str, prior: str, march: str, january: str
) -> None:
    """The printed first EUR 55 and second EUR 50 produce the dated minima."""
    agreement = load_ccnl(_ID)
    level = agreement.level_by_code(grade)
    salary = (
        level.base_salary
        if sector == "lapidei"
        else level.base_salary_by_subsector[sector]
    )
    assert Decimal(march) - Decimal(prior) == Decimal("55.00")
    assert Decimal(january) - Decimal(march) == Decimal("50.00")
    assert salary.value_at(date(2024, 3, 1)) == Decimal(march)
    assert salary.value_at(date(2024, 12, 31)) == Decimal(march)
    assert salary.value_at(date(2025, 1, 1)) == Decimal(january)
