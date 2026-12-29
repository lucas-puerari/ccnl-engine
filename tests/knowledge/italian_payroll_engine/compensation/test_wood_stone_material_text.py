"""Both signed materials retain their own rules when the firm is a PMI."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


@pytest.mark.parametrize("material", ["legno", "lapidei"])
def test_pmi_retains_material_rules(material: str) -> None:
    """The signed PMI difference is pay, not sickness, leave or travel."""
    agreement = load_ccnl(_ID)
    assert agreement.work_rules is not None
    rules = agreement.work_rules.subsector_rules
    for field in type(rules[material]).model_fields:
        if material == "legno" and field in {"home_work", "fine_caps"}:
            continue
        assert getattr(rules[material + "_pmi"], field) == getattr(
            rules[material], field
        )
    for level in agreement.levels:
        if material not in level.subsectors:
            continue
        assert level.subsectors == (material, material + "_pmi")
        assert level.default_subsector == material
        assert set(level.base_salary_by_subsector) == {material + "_pmi"}
        craft = level.base_salary.value_at(date(2026, 1, 1))
        pmi = level.base_salary_by_subsector[material + "_pmi"].value_at(
            date(2026, 1, 1)
        )
        assert pmi > craft


def test_signed_wood_and_stone_pmi_difference_at_reference_levels() -> None:
    """The first January 2026 PMI tables are eleven euros above craft."""
    agreement = load_ccnl(_ID)
    for code, material, craft, pmi in (
        ("D", "legno", "1639.71", "1650.71"),
        ("5", "lapidei", "1718.71", "1729.71"),
    ):
        level = agreement.level_by_code(code)
        assert level.base_salary.value_at(date(2026, 1, 1)) == Decimal(craft)
        assert level.base_salary_by_subsector[material + "_pmi"].value_at(
            date(2026, 1, 1)
        ) == Decimal(pmi)
        assert Decimal(pmi) - Decimal(craft) == Decimal(11)
