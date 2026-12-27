"""An omitted material is derived only for levels that identify it."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine import EmployerProfile, Headcount
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.inputs import WorkerCategory
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from ccnl_engine.period.results import PeriodResult

_ID = "legno-lapidei-artigianato-confartigianato"


def _run(subsector: str | None) -> PeriodResult:
    """Run the stone level at the signed January 2026 minimum.

    Returns:
        The period result, or the input error for an invalid pair.
    """
    return commercio_run(
        ccnl_id=_ID,
        level_code="5",
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
    )


def test_omitted_stone_material_matches_explicit_stone() -> None:
    """Stone never falls back to wood rules or the PMI wage."""
    implicit = _run(None)
    explicit = _run("lapidei")
    assert implicit.period_gross == explicit.period_gross
    assert any(
        item.amount == Decimal("1718.71")
        for item in implicit.pay_items
        if item.item_id.startswith("base_salary")
    )
    assert any(
        issue.code == "pay_table_subsector_default" and not issue.blocks
        for issue in implicit.issues
    )


def test_wood_material_cannot_select_stone_level() -> None:
    """Wrong pairs are invalid, not silently priced as wood."""
    with pytest.raises(InvalidInputError):
        _run("legno")


def test_old_ambiguous_pmi_is_not_an_alias() -> None:
    """An employer must state its material as well as firm size."""
    with pytest.raises(InvalidInputError):
        _run("pmi")
