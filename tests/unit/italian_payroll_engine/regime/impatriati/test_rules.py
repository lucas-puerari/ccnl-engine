"""The impatriati regime (D.Lgs. 209/2023 art. 5) on the taxable of a run.

Hand computations: 50% of the covered income taxable, 40% with a minor
child; covered only within 600,000 EUR of income a year, the rest in full;
five tax periods from the year of the move.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime
from italian_payroll_engine.regime.impatriati.rules import impatriati_reduction

_MOVED = ImpatriatiRegime(date(2026, 1, 1), minor_child=False)
_CHILD = ImpatriatiRegime(date(2026, 1, 1), minor_child=True)


@pytest.mark.parametrize(
    ("regime", "year", "income", "before", "cut"),
    [
        (None, 2026, "2000", "0", "0"),
        (_MOVED, 2026, "2000", "0", "1000.00"),
        (_CHILD, 2026, "2000", "0", "1200.00"),
        # 1,000 left of the 600,000 limit: half of it out, the rest in full.
        (_MOVED, 2026, "2000", "599000", "500.00"),
        (_MOVED, 2026, "2000", "650000", "0"),
        (_MOVED, 2026, "0", "0", "0"),
        (_MOVED, 2026, "-10", "0", "0"),
        # The year of the move and four more: 2026 to 2030.
        (_MOVED, 2030, "2000", "0", "1000.00"),
        (_MOVED, 2031, "2000", "0", "0"),
        (_MOVED, 2025, "2000", "0", "0"),
    ],
)
def test_the_share_of_the_covered_income_comes_out(
    regime: ImpatriatiRegime | None, year: int, income: str, before: str, cut: str
) -> None:
    """Hand oracle of art. 5 cc. 1, 3 and 4."""
    assert impatriati_reduction(
        regime, year, Decimal(income), Decimal(before)
    ) == Decimal(cut)


def test_the_child_condition_is_a_bool() -> None:
    """``minor_child`` is true, false or not stated."""
    with pytest.raises(InvalidInputError):
        ImpatriatiRegime(date(2026, 1, 1), minor_child="yes")  # type: ignore[arg-type]
    assert ImpatriatiRegime(date(2026, 1, 1)).minor_child is None
