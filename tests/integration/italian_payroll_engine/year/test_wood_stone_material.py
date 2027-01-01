"""Year-calendar material selection and request material inference."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.competence.services import calculate_competence_year
from tests.unit.italian_payroll_engine.builders import year_plan

_ID = "legno-lapidei-artigianato-confartigianato"


@pytest.mark.parametrize(
    ("subsector", "minimum", "warn"),
    [
        (None, "1718.71", True),
        ("lapidei", "1718.71", False),
        ("lapidei_pmi", "1729.71", False),
    ],
)
def test_year_run_keeps_material_and_craft_notice(
    subsector: str | None, minimum: str, warn: bool
) -> None:
    """The year calendar and its first run agree on the material and wage."""
    plan = year_plan(
        2026,
        _ID,
        "5",
        employer=replace(year_plan(2026, _ID, "5").employer, subsector=subsector),
    )
    year = calculate_competence_year(
        plan, repo=bundled_repository(), resolver=bundled_policies(), limit=1
    )
    (first,) = year.period_results
    assert any(
        item.amount == Decimal(minimum)
        for item in first.pay_items
        if item.item_id.startswith("base_salary")
    )
    assert any(i.code == "pay_table_subsector_default" for i in first.issues) is warn


def test_year_rejects_wrong_material_for_stone() -> None:
    """A calendar cannot turn a stone level into a wood worker."""
    plan = year_plan(
        2026,
        _ID,
        "5",
        employer=replace(year_plan(2026, _ID, "5").employer, subsector="legno"),
    )
    with pytest.raises(InvalidInputError):
        calculate_competence_year(
            plan, repo=bundled_repository(), resolver=bundled_policies(), limit=1
        )
