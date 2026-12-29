"""2014 apprentice sickness variants cannot inherit another sector or category."""

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant
from italian_payroll_engine.working_time.subsector.rules import with_subsector

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


@pytest.mark.parametrize(
    ("sector", "window", "waiting"),
    [("legno", 12, 7), ("lapidei", 18, 6)],
)
def test_apprentice_manual_rules_select_sector_without_leaking(
    sector: str, window: int, waiting: int
) -> None:
    """The apprentice gets the correct carenza boundary and nine-month window."""
    chosen, _ = with_subsector(load_ccnl(_ID), sector, WorkerCategory.OPERAIO)
    selected = with_sickness_variant(chosen, WorkerCategory.OPERAIO, Apprentice(6))
    assert selected.work_rules is not None
    rules = selected.work_rules.sickness_rules
    assert rules is not None
    assert rules.carenza_min_days == waiting
    assert rules.comporto_windows[0].window_months == window
    assert rules.day_bands[-1].integration_rate == Decimal(0)


def test_without_category_keeps_fallback_sickness_rule() -> None:
    """A missing category cannot select an unrelated apprentice category."""
    chosen, _ = with_subsector(load_ccnl(_ID), "lapidei", None)
    selected = with_sickness_variant(chosen, None, Apprentice(6))
    assert selected.work_rules is not None
    assert chosen.work_rules is not None
    assert selected.work_rules.sickness_rules is chosen.work_rules.sickness_rules
