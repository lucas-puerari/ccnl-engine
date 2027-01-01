"""The closed municipal list makes the rates of the capoluoghi final.

The bundled 2026 list was retrieved after 20 December 2026, when a delibera
can no longer take effect for the year (D.Lgs. 23/2011 art. 14 c. 8): the
base case of a payable pilot has no surtax blocker for a resident of any
capoluogo di regione.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodFacts,
)
from italian_payroll_engine.inputs import (
    CurrentYearTaxFacts,
    EmploymentPeriod,
    EmploymentSector,
    FamilyComposition,
    InailCoverage,
    IncomeEstimateQuality,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

_HIRED = date(2026, 1, 1)
#: Capoluoghi di regione and their region: (Belfiore code, region code).
_CAPOLUOGHI = (
    ("L219", "IT-21"),
    ("A326", "IT-23"),
    ("F205", "IT-25"),
    ("L378", "IT-TN"),
    ("L736", "IT-34"),
    ("L424", "IT-36"),
    ("D969", "IT-42"),
    ("A944", "IT-45"),
    ("D612", "IT-52"),
    ("G478", "IT-55"),
    ("A271", "IT-57"),
    ("H501", "IT-62"),
    ("A345", "IT-65"),
    ("B519", "IT-67"),
    ("F839", "IT-72"),
    ("A662", "IT-75"),
    ("G942", "IT-77"),
    ("C352", "IT-78"),
    ("G273", "IT-82"),
    ("B354", "IT-88"),
)
#: Perugia exempts a category of income, which the engine does not apply.
_SPECIFIC_EXEMPTIONS = frozenset({"G478"})


@pytest.fixture(scope="module")
def engine() -> PayrollEngine:
    """Return the bundled engine in operational mode.

    Returns:
        The engine.
    """
    return PayrollEngine.bundled(mode="operational")


@pytest.mark.parametrize(("comune", "regione"), _CAPOLUOGHI)
def test_a_closed_list_leaves_no_surtax_blocker(
    engine: PayrollEngine, comune: str, regione: str
) -> None:
    """A resident of a capoluogo has no surtax blocker.

    Chimica pays 1 November on a Sunday (art. 11); 4 October, a holiday since
    L. 151/2025, is the one other blocker of the year.
    """
    year = engine.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id="chimica-farmaceutica-federchimica",
                level_code="D1",
                contract_type=Permanent(),
                category=WorkerCategory.IMPIEGATO,
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                roles=frozenset(),
                sector=EmploymentSector.PRIVATE,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=True,
            ),
            employer=EmployerProfile(
                inail_rate=InailCoverage.NOT_APPLICABLE,
                headcount=Headcount(60),
                provincial_pay_element=False,
                second_level_premium=True,
            ),
            prior_year=PriorYearTaxFacts(employment_income=Decimal(40000)),
            current_year=CurrentYearTaxFacts(
                tax_year=2026,
                other_employment_income=Decimal(0),
                other_employment_inps_base=Decimal(0),
                other_income=Decimal(0),
                main_dwelling_income=Decimal(0),
                exempt_regime_income=Decimal(0),
                estimated_on=_HIRED,
                quality=IncomeEstimateQuality.DECLARED,
            ),
            default_facts=PeriodFacts(
                regione=regione,
                comune_belfiore=comune,
                family_composition=FamilyComposition(),
            ),
        )
    )
    blockers = [b for b in year.blockers if b.feature != "sunday_holiday"]
    assert {b.detail for b in year.blockers} - {b.detail for b in blockers} <= {
        "sunday_holiday_ccnl_clause"
    }
    details = {b.detail for b in blockers}
    if comune in _SPECIFIC_EXEMPTIONS:
        assert details
        assert not any("prior_year" in detail for detail in details)
        assert all(
            b.feature == "addizionale_comunale" or "specific" in b.detail
            for b in blockers
        )
    else:
        assert details == set()
        assert all(r.is_payable for r in year.period_results if r.period_id.month != 10)
