"""Edilizia artigianato: a percentage track by category and on another level.

Allegato D arts. 6-8 (PDF pp. 167-169): at level 3 the operaio is of the 2nd
group, on the pay of level 3, and the impiegato has the 3rd, on that of level 2;
after the training each has the pay of the level reached.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.rules import _apprentice_chain
from italian_payroll_engine.apprenticeship.selection.rules import select_track
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.inputs import Apprentice, WorkerCategory

_CCNL = load_ccnl("edilizia-artigianato-cna")
_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


@pytest.mark.parametrize(
    ("level", "category", "track"),
    [
        ("3", _O, "gruppo_2_operai"),
        ("3", _I, "gruppo_3_impiegati"),
        ("4", _O, "gruppo_1_operai"),
        ("4", _I, "gruppo_2_impiegati"),
        ("7", None, "gruppo_1_impiegati"),
    ],
)
def test_the_track_of_the_category(
    level: str, category: WorkerCategory | None, track: str
) -> None:
    """One track of the level for each category; level 7 has a single one."""
    found = select_track(_CCNL, _CCNL.level_by_code(level), Apprentice(0), category)

    assert found.name == track


def test_the_category_is_asked_where_it_changes_the_track() -> None:
    """Level 3 without a category: two tracks."""
    with pytest.raises(MissingRequiredFactError, match="worker category"):
        select_track(_CCNL, _CCNL.level_by_code("3"), Apprentice(0))


@pytest.mark.parametrize(
    ("months", "base", "share"),
    [(59, "1426.72", "0.96"), (60, "2218.96", "1.00")],
)
def test_the_level_paid_during_and_after_the_training(
    months: int, base: str, share: str
) -> None:
    """96% of level 3 up to the 60th month, then level 7 whole."""
    chain, pct, code = _apprentice_chain(
        _CCNL,
        _CCNL.level_by_code("7"),
        Apprentice(months),
        0,
        frozenset(),
        date(2026, 3, 1),
        worker_category=_I,
    )

    assert (chain.base, pct, code) == (Decimal(base), Decimal(share), None)
