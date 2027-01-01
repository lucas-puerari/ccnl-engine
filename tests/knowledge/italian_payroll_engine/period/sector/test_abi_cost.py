"""March 2026 ABI employer cost, hand worked from the cited texts.

CCNL of 14 July 2025, Annex 2 pp. 295-296 and Art. 31 declaration p. 65:
2742.34 + 258 / 12 = 2763.84. Twelve instalments are a scenario assumption.
INPS credit table (2012, p. 22), with statutory derivation for 2026:
2764 x 23.81% = 658.11; 2764 x 2.95% = 81.54. Circular 90/2015,
p. 11, C.1(a), D.I. 83486/2014 art. 6(2): 2764 x 0.133% = 3.68.
INAIL at a synthetic 5 per mille: 2763.84 x 0.005 = 13.82.
CCNL Art. 90(2), p. 219, Civil Code art. 2120 and L. 297/1982 art. 3:
2742.34 / 13.5 - 2764 x 0.005 = 189.32. No cash charge in March for
FOC or Prosolidar (CCNL Art. 35 pp. 70-71; renewal Art. 22 p. 46).
Cost: 2763.84 + 743.33 + 13.82 + 189.32 = 3710.31.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
)
from italian_payroll_engine.inputs import (
    CurrentYearTaxFacts,
    EmploymentPeriod,
    EmploymentSector,
    FamilyComposition,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

pytestmark = pytest.mark.legal_scenario


def test_abi_march_employer_cost() -> None:
    """The signed gross and all employer-side components price a complete run."""
    start = date(2026, 1, 1)
    year = PayrollEngine.bundled().calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            opening_state=fresh_tax_year(2026, leave_balances=()),
            employment=Employment(
                ccnl_id="bancari-abi",
                level_code="3A1",
                seniority=new_hire(),
                roles=frozenset(),
                category=WorkerCategory.IMPIEGATO,
                weekly_hours=WeeklyHours(Decimal(37)),
                full_time_weekly_hours=WeeklyHours(Decimal(37)),
                employment_period=EmploymentPeriod(start),
                contract_type=Permanent(),
                sector=EmploymentSector.PRIVATE,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                inail_rate=Decimal(5),
                contractual_funds=frozenset({"prosolidar"}),
                second_level_premium=False,
            ),
            default_facts=PeriodFacts(
                regione="IT-25",
                comune_belfiore="F205",
                family_composition=FamilyComposition(),
            ),
            prior_year=PriorYearTaxFacts(employment_income=Decimal(0)),
            current_year=CurrentYearTaxFacts.employment_only(2026, start),
        )
    )
    result = next(
        r for r in year.period_results if r.run == PayrollRun.regular(2026, 3)
    )
    assert result.period_gross == Decimal("2763.84")
    (inail,) = [
        item.amount for item in result.pay_items if item.item_id.startswith("inail_")
    ]
    assert inail == Decimal("13.82")
    postings = {
        "employer_contributions": Decimal("757.15"),
        "tfr_accrual": Decimal("189.32"),
    }
    for account, expected in postings.items():
        assert (
            sum(e.amount for e in result.ledger_entries if e.account == account)
            == expected
        )
    assert result.period_employer_cost == Decimal("3710.31")
    assert result.is_employer_cost_complete, result.blockers
