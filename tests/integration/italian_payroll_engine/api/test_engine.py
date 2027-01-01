"""What the engine facade hands to the catalog and to the tax year."""

from __future__ import annotations

from decimal import localcontext

from italian_payroll_engine import PayrollEngine, TaxYearPlan
from italian_payroll_engine.assurance.policies import EngineMode
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)


def test_a_tax_year_carries_the_mode_and_bundle_of_the_engine() -> None:
    """Its runs are those of the competence year, whatever the caller's digits."""
    engine = PayrollEngine.bundled(mode=EngineMode.OPERATIONAL)
    plan = year(commercio_l4())
    runs = engine.calculate_competence_year(plan).period_results

    with localcontext(prec=3):
        result = engine.calculate_tax_year(TaxYearPlan(2026, (plan,)))

    assert result.period_results == runs
