"""The yearly cut of the employer contributions of the building firms.

INPS circ. 131 of 23 December 2026 (sha256 14bd3d2e50f8), p. 2: 11.50% of the
contributions "per le assicurazioni sociali diverse da quella pensionistica",
"ai soli operai occupati per 40 ore a settimana", not on the 0.30% for
continuing training; p. 3: not with a relief that admits no other cut.

Firm of 20 employees, operaio of level 1 on 160 hours of May 2026:

- industry: the employer owes 34.28%, 23.81% of it IVS: 10.47% on 1,870 is
  195.79.  Less the 0.30% (5.61) the base is 190.18, and 11.50% of it 21.87.
- craft: 7.82% + 0.60% of CIGS on 1,850 is 155.76 (the whole contribution
  rounded once), less 5.55 it is 150.21, and the cut 17.27.
"""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.contribution.building.models import BuildingReduction
from italian_payroll_engine.contribution.building.services import (
    BUILDING_COMPONENT,
    with_building_reduction,
)
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.severance.relief.services import (
    GUARANTEE_FUND_COMPONENT,
    RELIEF_COMPONENT,
)

_RULE = BuildingReduction.model_validate({
    "share": "0.1150",
    "excluded_rate": "0.0030",
    "provenance": {"status": "missing"},
})


def _component(name: str, base: str, rate: str, amount: str) -> ContributionComponent:
    return ContributionComponent(name, Decimal(base), Decimal(rate), Decimal(amount))


def test_the_base_is_net_of_the_tfr_compensations() -> None:
    """Note 2 of the circular: 195.79 - 3.74 - 5.24 - 5.61 = 181.20; 20.84."""
    breakdown = ContributionBreakdown(
        employee=Decimal("177.46"),
        employer=Decimal("632.06"),
        components=(
            _component("ivs_employer", "1870.00", "0.2381", "445.25"),
            _component("non_ivs_employer", "1870.00", "0.1047", "195.79"),
            _component(GUARANTEE_FUND_COMPONENT, "1870.00", "-0.0020", "-3.74"),
            _component(RELIEF_COMPONENT, "1870.00", "-0.0028", "-5.24"),
        ),
    )
    cut = with_building_reduction(_RULE, breakdown)
    assert cut.components[-1] == _component(
        BUILDING_COMPONENT, "181.20", "-0.1150", "-20.84"
    )
    assert cut.employer == Decimal("611.22")
    assert cut.employee == Decimal("177.46")


def test_nothing_is_cut_without_contributions_to_cut() -> None:
    """No minor contributions, or only the 0.30%: the breakdown is unchanged."""
    ivs = _component("ivs_employer", "1870.00", "0.2381", "445.25")
    training = _component("non_ivs_employer", "1870.00", "0.0030", "5.61")
    lower = _component("non_ivs_employer", "1870.00", "0.0020", "3.74")
    for components in ((ivs,), (ivs, training), (ivs, lower)):
        breakdown = ContributionBreakdown(Decimal(0), Decimal(450), components)
        assert with_building_reduction(_RULE, breakdown) is breakdown
