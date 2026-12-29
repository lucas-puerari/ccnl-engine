"""2018 art. 24 pp. 14-19; 2014 stone art. 24 bis pp. 26-29.

'Categoria A super - quadri'; A 'gli impiegati'; F 'gli operai comuni';
stone 1 'Quadro', 2 'lavoratori impiegati', 7 'manovalanza'.
At wood A January 2026 EUR 2,079.31, applying the artisan employer
impiegato rate 24.71% rather than default operaio 26.93% changes the
base contribution by EUR 46.16. These rates are program inputs, not CCNL.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


@pytest.mark.parametrize(
    ("level", "category"),
    [
        ("AS", WorkerCategory.QUADRO),
        ("A", WorkerCategory.IMPIEGATO),
        ("F", WorkerCategory.OPERAIO),
        ("1", WorkerCategory.QUADRO),
        ("2", WorkerCategory.IMPIEGATO),
        ("7", WorkerCategory.OPERAIO),
    ],
)
def test_only_one_category_in_classification(
    level: str, category: WorkerCategory
) -> None:
    """The level resolves the category without a caller choice."""
    assert (
        next(item for item in load_ccnl(_ID).levels if item.code == level).category
        is category
    )
    result = march_run(_ID, level, None)
    assert "employer_rate_category_assumed" not in {i.code for i in result.issues}
    other = (
        WorkerCategory.OPERAIO
        if category is not WorkerCategory.OPERAIO
        else WorkerCategory.IMPIEGATO
    )
    with pytest.raises(InvalidInputError, match="not admitted by level"):
        march_run(_ID, level, other)


@pytest.mark.parametrize("level", ["B", "CS", "C", "D", "E", "3", "4", "5", "6"])
def test_mixed_levels_still_require_category(level: str) -> None:
    """Mixed levels cannot supply a category on their own."""
    assert (
        next(item for item in load_ccnl(_ID).levels if item.code == level).category
        is None
    )


def test_wood_a_employer_base_rate_difference_by_hand() -> None:
    """Choosing the correct category saves EUR 46.16 at January's base."""
    # Signed 2024 table January 2026 A: EUR 2079.31. Artisan rates
    # come from the contribution schedule, not from the classification.
    salary = Decimal("2079.31")
    assert (salary * (Decimal("0.2693") - Decimal("0.2471"))).quantize(
        Decimal("0.01")
    ) == Decimal("46.16")
    wood_a = next(item for item in load_ccnl(_ID).levels if item.code == "A")
    assert wood_a.base_salary.value_at(date(2026, 1, 1)) == salary
