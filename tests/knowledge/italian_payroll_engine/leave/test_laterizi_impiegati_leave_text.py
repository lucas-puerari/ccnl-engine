"""Laterizi art. 88 (signed CCNL of 12 February 2020, p. 79): impiegati ferie.

"4 settimane in caso di anzianità di servizio da 1 a 10 anni compiuti; 4
settimane più 1 giorno [...] da oltre 10 fino a 16 anni compiuti; 5 settimane
[...] oltre i 16 anni compiuti", five working days making a week: 20, 21 and
25 days.  The quadri take the same rule; the operai keep four weeks (art. 81).
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant

pytestmark = pytest.mark.census("laterizi-industria-f021")

_LATERIZI = load_ccnl("laterizi-industria-f021")


def _tiers(category: WorkerCategory | None) -> list[tuple[int, str]]:
    ccnl = with_sickness_variant(_LATERIZI, category, Permanent())
    assert ccnl.work_rules is not None
    rules = ccnl.work_rules.leave_rules
    assert rules is not None
    return [(t.service_months_min, str(t.annual_days)) for t in rules.entitlement_tiers]


@pytest.mark.parametrize("category", [WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO])
def test_the_impiegati_tiers_of_art_88(category: WorkerCategory) -> None:
    """20 days, 21 after 10 years, 25 after 16."""
    assert _tiers(category) == [(0, "20"), (120, "21"), (192, "25")]


def test_the_operai_keep_four_weeks() -> None:
    """Art. 81: four weeks at any seniority."""
    assert _tiers(WorkerCategory.OPERAIO) == [(0, "20")]
