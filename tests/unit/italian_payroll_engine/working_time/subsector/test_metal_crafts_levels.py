"""The levels of a sub-sector of Metalmeccanica artigianato: pay, step, category."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.working_time.subsector.rules import with_subsector

pytestmark = pytest.mark.census("metalmeccanico-artigianato")

_CCNL = load_ccnl("metalmeccanico-artigianato")
_DAY = date(2026, 3, 1)
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


@pytest.mark.parametrize(
    ("subsector", "minimum", "months", "category"),
    [
        (None, "1521.84", {_IMPIEGATO: 12, _OPERAIO: 24}, _IMPIEGATO),
        ("metalmeccanica", "1521.84", {_IMPIEGATO: 12, _OPERAIO: 24}, _IMPIEGATO),
        ("orafi", "1514.02", {_IMPIEGATO: 12, _OPERAIO: 24}, _IMPIEGATO),
        ("odontotecnica", "1459.60", {_OPERAIO: 10}, None),
        ("restauro", "1632.04", {_IMPIEGATO: 24, _OPERAIO: 24}, _IMPIEGATO),
    ],
)
def test_the_sixth_and_the_first_level_of_the_sub_sector(
    subsector: str | None,
    minimum: str,
    months: dict[WorkerCategory, int],
    category: WorkerCategory | None,
) -> None:
    """The sixth takes the table and the months, the first its open category."""
    ccnl, _ = with_subsector(_CCNL, subsector, _OPERAIO)
    sixth = ccnl.level_by_code("6")
    assert sixth.base_salary.value_at(_DAY) == Decimal(minimum)
    assert sixth.transition_category_months == months
    assert sixth.transition_to == "5"
    assert ccnl.level_by_code("1").category is category
    assert ccnl.level_by_code("5").transition_category_months == {}


def test_the_levels_are_kept_where_nothing_changes() -> None:
    """No level is copied for a sub-sector with the general table."""
    general = [level for level in _CCNL.levels if not level.subsectors]
    ccnl, _ = with_subsector(_CCNL, "metalmeccanica", _OPERAIO)
    assert all(a is b for a, b in zip(ccnl.levels, general, strict=True))
