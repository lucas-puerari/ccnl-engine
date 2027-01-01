"""An omitted material is derived only for levels that identify it."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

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
    with pytest.raises(InvalidInputError):
        _run("legno_pmi")


def test_wood_level_defaults_to_craft_and_keeps_the_notice() -> None:
    """A letter level uses wood, not the small-firm wage, when unstated."""
    implicit = commercio_run(
        ccnl_id=_ID,
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(20)),
    )
    assert any(
        item.amount == Decimal("1639.71")
        for item in implicit.pay_items
        if item.item_id.startswith("base_salary")
    )
    assert any(
        issue.code == "pay_table_subsector_default"
        and not issue.blocks
        and "legno_pmi" in issue.message
        for issue in implicit.issues
    )


def test_stone_pmi_does_not_get_a_craft_notice() -> None:
    """An explicitly priced small firm is not warned of a default."""
    result = _run("lapidei_pmi")
    assert any(
        item.amount == Decimal("1729.71")
        for item in result.pay_items
        if item.item_id.startswith("base_salary")
    )
    assert not any(i.code == "pay_table_subsector_default" for i in result.issues)


def test_old_ambiguous_pmi_is_not_an_alias() -> None:
    """An employer must state its material as well as firm size."""
    with pytest.raises(InvalidInputError):
        _run("pmi")
