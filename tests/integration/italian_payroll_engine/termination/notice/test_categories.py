"""Tabacco art. 39: level 3B holds impiegati and operai, each its own notice.

"Il licenziamento dell'operaio [...] con un preavviso di una settimana";
the impiegati "mesi 2, 3, 4 [...] fino a 5 anni, da 5 a 10 anni, superiore a
10 anni", from the middle or the end of the month.  Without the category
the run asks it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from tests.integration.italian_payroll_engine.termination.notice.test_handlers import (
    _march,
)

_TABACCO = "tabacco-apti"


def _notice(
    category: WorkerCategory | None,
) -> tuple[list[tuple[str, Decimal | None]], list[str]]:
    return _march(
        _TABACCO,
        "3B",
        category,  # type: ignore[arg-type]
        TerminationCause.DISMISSAL,
        date(2026, 3, 2),
        date(2026, 3, 2),
    )


@pytest.mark.census("tabacco-apti")
@pytest.mark.parametrize(
    ("category", "amount"),
    [
        (WorkerCategory.OPERAIO, "514.42"),  # 7/30 of 2204.68
        (WorkerCategory.IMPIEGATO, "4409.35"),  # two months
    ],
)
def test_the_category_selects_the_ladder_of_3b(
    category: WorkerCategory, amount: str
) -> None:
    """A week for the operaio, two months for the impiegato."""
    decisions, _ = _notice(category)

    assert decisions[0] == ("notice_indemnity_due", Decimal(amount))


def test_without_the_category_the_run_asks_it() -> None:
    """Every band of 3B is for a category: the category is a missing fact."""
    decisions, issues = _notice(None)

    assert decisions == []
    assert "notice_category_unknown" in issues
