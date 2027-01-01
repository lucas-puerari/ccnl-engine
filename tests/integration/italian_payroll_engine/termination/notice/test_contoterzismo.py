"""Contoterzismo art. 38: levels 2 to 5 hold operai and impiegati.

"a) operai: 2 mesi in caso di licenziamento ed 1 mese in caso di
dimissioni"; the impiegati of levels 5 and 4 one month up to 5 years.  Art.
8 lists both categories in level 4, so the worker's category selects the
ladder, and without it the run asks it.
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


def _notice(
    category: WorkerCategory | None,
) -> tuple[list[tuple[str, Decimal | None]], list[str]]:
    return _march(
        "contoterzismo-caiagromec",
        "4",
        category,  # type: ignore[arg-type]
        TerminationCause.DISMISSAL,
        date(2026, 3, 2),
        date(2026, 3, 2),
    )


@pytest.mark.census("contoterzismo-caiagromec")
@pytest.mark.parametrize(
    ("category", "amount"),
    [
        (WorkerCategory.OPERAIO, "4116.30"),  # two months of 2058.15
        (WorkerCategory.IMPIEGATO, "2024.95"),  # one month
    ],
)
def test_the_category_selects_the_ladder_of_level_4(
    category: WorkerCategory, amount: str
) -> None:
    """Two months for the operaio, one for the impiegato up to 5 years."""
    decisions, _ = _notice(category)

    assert decisions[0] == ("notice_indemnity_due", Decimal(amount))


def test_without_the_category_the_run_asks_it() -> None:
    """Every band of level 4 is for a category: the category is missing."""
    decisions, issues = _notice(None)

    assert decisions == []
    assert "notice_category_unknown" in issues
