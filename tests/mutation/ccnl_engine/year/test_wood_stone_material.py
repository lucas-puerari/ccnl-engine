"""Year-calendar material selection and request material inference."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.category_months.rules import subsector_months
from ccnl_engine.period.context.request.material import employer_with_level_material
from ccnl_engine.year.payment.category import rules
from tests.unit.ccnl_engine.builders import year_plan

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL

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
