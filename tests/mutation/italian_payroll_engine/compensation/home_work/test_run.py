"""Runs of a home worker, where other rules read the pay by the tariffs.

Area comunicazione, level 4, artisan firm of ten employees, March 2026.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    EmploymentSector,
    HomeWorkFacts,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    TaxSector,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.period.results import PeriodResult

_ROLE = frozenset({"lavorante_a_domicilio"})
_HIRED = date(2026, 1, 1)


def _run(
    hired: date = _HIRED,
    *,
    treasury: bool | None = None,
    roles: frozenset[str] = _ROLE,
) -> PeriodResult:
    work = HomeWorkFacts(Decimal(1000), measured_hours=Decimal(80))
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="comunicazione-artigianato-confartigianato",
                level_code="4",
                contract_type=Permanent(),
                category=WorkerCategory.OPERAIO,
                roles=roles,
                employment_period=EmploymentPeriod(hired, None),
                sector=EmploymentSector.PRIVATE,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=treasury,
            ),
            employer=EmployerProfile(
                headcount=Headcount(10),
                inps_sector=TaxSector.ARTIGIANATO,
                contractual_funds=frozenset({"ebna", "sanarti"}),
            ),
            facts=PeriodFacts(home_work=work if roles else None, presence_days=15),
            prior_year=PriorYearTaxFacts(employment_income=Decimal(15000)),
            opening_state=PeriodState.zero(),
        )
    )


def _decision(result: PeriodResult, capability: str) -> CalculationDecision:
    (found,) = (d for d in result.decisions if d.capability == capability)
    return found


def _codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues}


def test_the_decision_names_the_facts() -> None:
    """The tariffs, not the table."""
    found = _decision(_run(), "base_salary")

    assert found.reason_code == "pay_chain_paid_by_home_work_tariffs"
    assert found.inputs["tariff_pay"] == Decimal(1000)
    assert found.amount == Decimal("1250.00")


def test_a_month_employed_in_part_pays_the_whole_tariffs() -> None:
    """Hired on 16 March: the work handed back has no days."""
    late = _decision(_run(date(2026, 3, 16)), "base_salary")

    assert late.amount == Decimal("1250.00")


def test_the_treasury_fund_is_not_asked() -> None:
    """The UniEmens document leaves the home workers out."""
    asked = "tfr_treasury_fund_unknown"

    assert asked not in _codes(_run())
    assert asked in _codes(_run(roles=frozenset()))
    with pytest.raises(InvalidInputError, match="does not cover home workers"):
        _run(treasury=True)


def test_the_tax_projects_the_tariffs_of_the_month() -> None:
    """Twelve months of 1,250.00 less the contributions, not thirteen of the table."""
    found = _decision(_run(), "irpef").inputs

    assert found["withholding_slots"] == "12"
    assert found["projected_taxable"] == Decimal("13598.99")


def test_the_renewal_inside_the_tariffs_is_not_measured() -> None:
    """160.00 of the minimo inside; of a tariff the part is not known."""
    regime = "rinnovo_substitute_tax"
    inside = _decision(_run(roles=frozenset()), regime)

    assert inside.inputs["increment"] == Decimal("160.00")
    assert _decision(_run(), regime).amount == 0
    assert "rinnovo_minimum_increment_unquantified" in _codes(_run())
