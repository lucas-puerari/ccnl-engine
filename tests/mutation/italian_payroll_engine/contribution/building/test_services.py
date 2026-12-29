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

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import InvalidInputError
from italian_payroll_engine.contribution.building.models import BuildingReduction
from italian_payroll_engine.contribution.building.services import (
    BUILDING_COMPONENT,
    with_building_reduction,
)
from italian_payroll_engine.contribution.exemption.inputs import (
    ContributionExemption,
    ExemptionMeasure,
)
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.inputs import Apprentice
from italian_payroll_engine.limitation.types import ResultTotal
from italian_payroll_engine.severance.relief.services import (
    GUARANTEE_FUND_COMPONENT,
    RELIEF_COMPONENT,
)
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_INDUSTRY = "edilizia-ance 1 operaio"
_CRAFT = "edilizia-artigianato-cna 1 operaio"
_UNKNOWN = "building_reduction_unknown"
_NO_RATE = "building_reduction_rate_unknown"
_RULE = BuildingReduction.model_validate({
    "share": "0.1150",
    "excluded_rate": "0.0030",
    "provenance": {"status": "missing"},
})


def _component(name: str, base: str, rate: str, amount: str) -> ContributionComponent:
    return ContributionComponent(name, Decimal(base), Decimal(rate), Decimal(amount))


def _cut(result: PeriodResult) -> list[ContributionComponent]:
    components = result.contribution_breakdown.components
    return [c for c in components if c.name == BUILDING_COMPONENT]


def _codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues if i.code.startswith("building")}


@pytest.mark.parametrize(
    ("worker", "base", "amount", "status"),
    [
        (_INDUSTRY, "190.18", "21.87", CalculationStatus.FINAL),
        # The craft firm of 20 does not say whether it owes the CIGS.
        (_CRAFT, "150.21", "17.27", CalculationStatus.PROVISIONAL),
    ],
)
def test_an_admitted_firm_pays_less_on_an_operaio(
    worker: str, base: str, amount: str, status: CalculationStatus
) -> None:
    """The employer cost falls by the cut; the pay of the worker stays."""
    full = building_payslip(worker, month=5, hours=160, reduction=False)
    cut = building_payslip(worker, month=5, hours=160, reduction=True)
    assert _cut(full) == []
    assert _cut(cut) == [_component(BUILDING_COMPONENT, base, "-0.1150", f"-{amount}")]
    assert full.period_employer_cost - cut.period_employer_cost == Decimal(amount)
    assert full.period_net == cut.period_net
    assert _codes(full) == _codes(cut) == set()
    traced = [d for d in cut.decisions if d.reason_code == "building_reduction_applied"]
    assert [(d.capability, d.status, d.rule, d.rule_version) for d in traced] == [
        ("inps_employer", status, "dl-244-1995-art29-c2", "2026")
    ]
    assert traced[0].inputs == {"base": base, "share": "0.1150"}
    assert traced[0].amount == Decimal(amount)


@pytest.mark.parametrize("worker", [_INDUSTRY, _CRAFT])
def test_a_firm_that_does_not_say_has_a_notice(worker: str) -> None:
    """No cut, and a notice on the employer cost alone that blocks nothing."""
    result = building_payslip(worker, month=5, hours=160)
    assert _cut(result) == []
    (issue,) = [i for i in result.issues if i.code == _UNKNOWN]
    assert issue.fact == "building_reduction"
    assert issue.capability == "inps_employer"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert not issue.blocks
    assert issue.totals == frozenset({ResultTotal.EMPLOYER_COST})


@pytest.mark.parametrize("stated", [True, None])
def test_an_office_worker_takes_no_cut(stated: bool | None) -> None:
    """The circular says "ai soli operai": no cut and no notice for a clerk."""
    result = building_payslip(
        "edilizia-artigianato-cna 5 impiegato", month=5, reduction=stated
    )
    assert _cut(result) == []
    assert _codes(result) == set()


@pytest.mark.parametrize("stated", [True, None])
def test_a_part_time_operaio_takes_no_cut(stated: bool | None) -> None:
    """It is not owed "per i lavoratori a tempo parziale"."""
    result = building_payslip(_INDUSTRY, month=5, hours=80, weekly=20, reduction=stated)
    assert _cut(result) == []
    assert _codes(result) == set()


def test_an_apprentice_takes_no_cut() -> None:
    """The sources do not name the apprentices: declared reading."""
    result = building_payslip(
        "edilizia-ance 2 operaio",
        month=5,
        hours=160,
        apprentice=Apprentice(5, "standard"),
        reduction=True,
    )
    assert _cut(result) == []
    assert _codes(result) == set()


def test_the_cut_of_2027_waits_for_its_decree() -> None:
    """The 11.50% is "per l'anno 2026": 2027 takes none, with a notice."""
    result = building_payslip(_INDUSTRY, year=2027, month=5, hours=160, reduction=True)
    assert _cut(result) == []
    (issue,) = [i for i in result.issues if i.code == _NO_RATE]
    assert not issue.blocks
    assert issue.fact is None
    assert issue.capability == "inps_employer"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.totals == frozenset({ResultTotal.EMPLOYER_COST})


def test_an_exempted_worker_takes_no_second_cut() -> None:
    """Par. 3 and DL 60/2024 art. 22 c. 8: the young exemption admits no other."""
    young = ContributionExemption(ExemptionMeasure.YOUNG, date(2026, 1, 1))
    hired = date(2026, 1, 1)
    for exemption, cuts in ((young, 0), (None, 1)):
        result = building_payslip(
            _INDUSTRY,
            month=5,
            hours=160,
            hired=hired,
            exemption=exemption,
            reduction=True,
        )
        assert len(_cut(result)) == cuts


def test_only_a_building_firm_takes_the_cut() -> None:
    """A firm of another sector that states it is an input error."""
    with pytest.raises(InvalidInputError, match="building_reduction: the cut is for"):
        building_payslip("metalmeccanico-artigianato 3 operaio", reduction=True)
    for stated in (False, None):
        result = building_payslip(
            "metalmeccanico-artigianato 3 operaio", reduction=stated
        )
        assert _codes(result) == set()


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
