"""Year-calendar material selection and request material inference."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.category_months.rules import subsector_months
from italian_payroll_engine.employment.change.inputs import EmploymentChange
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.period.context.request.material.services import (
    employer_with_level_material,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.competence.services import calculate_competence_year
from italian_payroll_engine.year.payment.category import rules
from tests.unit.italian_payroll_engine.builders import year_plan

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_ID = "legno-lapidei-artigianato-confartigianato"
_CCNL = load_ccnl(_ID)


@pytest.mark.parametrize(("level", "material"), [("5", "lapidei"), ("D", "legno")])
def test_year_calendar_infers_its_level_material(
    level: str, material: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The calendar reader uses the material even before the first run."""
    plan = year_plan(2026, _ID, level)
    observed: list[str | None] = []
    original = subsector_months

    def record(ccnl: CCNL, subsector: str | None) -> CCNL:
        """Record the calendar selection.

        Returns:
            The unchanged selection from the original reader.
        """
        observed.append(subsector)
        return original(ccnl, subsector)

    monkeypatch.setattr(rules, "subsector_months", record)
    rules.year_ccnl(_CCNL, plan)
    assert observed == [material]
    assert plan.employer.subsector is None  # The run still emits the craft notice.


@pytest.mark.parametrize(("level", "material"), [("5", "lapidei"), ("D", "legno")])
def test_only_an_unstated_employer_uses_the_level(level: str, material: str) -> None:
    """An explicit PMI material must never be replaced with craft."""
    plan = year_plan(2026, _ID, level)
    inferred, defaulted = employer_with_level_material(plan.employer, level, _CCNL)
    assert (inferred.subsector, defaulted) == (material, True)
    explicit = replace(plan.employer, subsector=f"{material}_pmi")
    assert employer_with_level_material(explicit, level, _CCNL) == (explicit, False)
    assert employer_with_level_material(plan.employer, "missing", _CCNL) == (
        plan.employer,
        False,
    )
    other = load_ccnl("aziende-termali-federterme")
    assert employer_with_level_material(plan.employer, level, other) == (
        plan.employer,
        False,
    )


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


def test_calendar_category_precedence_and_unknown_level() -> None:
    """Explicit category precedes classification; an unknown level has none."""
    plan = year_plan(2026, _ID, "5", category=WorkerCategory.IMPIEGATO)
    assert rules._category(_CCNL, plan.employment) == WorkerCategory.IMPIEGATO
    unknown = year_plan(2026, _ID, "unknown")
    assert rules._category(_CCNL, unknown.employment) is None


def test_calendar_retains_months_across_a_same_entitlement_change() -> None:
    """A change of category with equal extra months still has one calendar."""
    plan = year_plan(2026, _ID, "5", category=WorkerCategory.OPERAIO)
    plan = replace(
        plan,
        employment_changes=(
            EmploymentChange(date(2026, 6, 1), category=WorkerCategory.IMPIEGATO),
        ),
    )
    assert rules.year_ccnl(_CCNL, plan).parameters.additional_months == (
        rules.year_ccnl(_CCNL, year_plan(2026, _ID, "5")).parameters.additional_months
    )


def test_calendar_rejects_different_category_entitlements() -> None:
    """A year cannot have two incompatible extra-month calendars."""
    ccnl_id = "edilizia-pmi-confapi-aniem"
    plan = year_plan(2026, ccnl_id, "1", category=WorkerCategory.OPERAIO)
    plan = replace(
        plan,
        employment_changes=(
            EmploymentChange(date(2026, 6, 1), category=WorkerCategory.IMPIEGATO),
        ),
    )
    with pytest.raises(InvalidInputError, match="different number of months"):
        rules.year_ccnl(load_ccnl(ccnl_id), plan)
