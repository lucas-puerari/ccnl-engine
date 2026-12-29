"""A subsector's home-work clause must not leak to a different subsector."""

from decimal import Decimal

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.working_time.subsector.rules import with_subsector


def test_wood_home_worker_clause_is_selected_only_for_wood() -> None:
    """The two sectors share the agreement but not this contractual tariff."""
    agreement = load_ccnl("legno-lapidei-artigianato-confartigianato")
    wood, _ = with_subsector(agreement, "legno", WorkerCategory.OPERAIO)
    stone, _ = with_subsector(agreement, "lapidei", WorkerCategory.OPERAIO)
    assert wood.parameters.home_work is not None
    assert wood.parameters.home_work.indirect_share == Decimal("0.22")
    assert stone.parameters.home_work is None
