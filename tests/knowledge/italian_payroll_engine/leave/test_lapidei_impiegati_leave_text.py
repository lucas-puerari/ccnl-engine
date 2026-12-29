"""Lapidei art. 93 (signed 2008 text, p. 56): the ferie of the impiegati.

"quattro settimane per anzianità di servizio fino ai 5 anni compiuti;
quattro settimane + 1 giorno ... da oltre i 5 anni e fino ai 15 anni
compiuti; quattro settimane + 4 giorni ... da oltre i 15 anni e fino ai 18
anni compiuti; cinque settimane per anzianità di servizio oltre i 18 anni
compiuti."

On a five-day week: 20, 21, 24 and 25 days. The quadri take the same rule;
the operai keep four weeks (art. 76).
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant

pytestmark = pytest.mark.census("lapidei-industria")

_LAPIDEI = load_ccnl("lapidei-industria")


def _tiers(category: WorkerCategory | None) -> list[tuple[int, str]]:
    ccnl = with_sickness_variant(_LAPIDEI, category, Permanent())
    assert ccnl.work_rules is not None
    rules = ccnl.work_rules.leave_rules
    assert rules is not None
    return [(t.service_months_min, str(t.annual_days)) for t in rules.entitlement_tiers]


@pytest.mark.parametrize("category", [WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO])
def test_the_impiegati_tiers_of_art_93(category: WorkerCategory) -> None:
    """20 days, 21 after 5 years, 24 after 15, 25 after 18."""
    assert _tiers(category) == [(0, "20"), (60, "21"), (180, "24"), (216, "25")]


def test_the_operai_keep_four_weeks() -> None:
    """Art. 76: four weeks at any seniority."""
    assert _tiers(WorkerCategory.OPERAIO) == [(0, "20")]
