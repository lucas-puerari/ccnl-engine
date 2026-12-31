"""December 2026 ANASTE employer cost, hand worked from primary sources.

Signed CCNL of 9 October 2026, PDF pp. 64, 66, 80 and 83: level 4
is EUR 1602.10 from October; a December hire earns one twelfth of that
on the thirteenth and no separate fourteenth (included in the minimum).
The ordinary salary and thirteenth both count for TFR under Art. 99.
The employer subscribes to Art. 104: EUR 10, plus 10% INPS solidarity,
on the regular payment only. INAIL is a stated example PAT rate of 5 per
thousand, not a sector tariff.

INPS Circ. 117/2022, Annex 1 pp. 1-2, transcribed in
knowledge/contribution/2026/terziario.json: 23.81% employer IVS, and
1.31 + 0.30 + 0.20 + 0.68 + 0.24 + 2.44 + 0.53333 = 5.70333%
other employer INPS (FIS 0.80%, two thirds to the employer; 10 staff,
no CIGS). Worker rate: 9.19 + 0.26667 = 9.45667%; combined: 38.97%.
UniEmens technical document, DatiRetributivi/Contributo: round the
combined contribution to cents on the whole-euro base, then subtract
the worker's own rounded contribution. INAIL uses gross times 0.005.
TFR is gross / 13.5 less 0.50% of the whole-euro INPS base (L. 297/1982 art. 3).

Regular: 1602.10, base 1602; INPS 624.30 - 151.50 = 472.80, INAIL 8.01,
TFR 118.67 - 8.01, fund 10.00 + 1.00; total 2204.57.
Thirteenth: 133.51, base 134; INPS 52.22 - 12.67 = 39.55, INAIL 0.67,
TFR 9.89 - 0.67, no fund; total 182.95.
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
    PeriodResult,
)
from italian_payroll_engine.inputs import (
    CurrentYearTaxFacts,
    EmploymentPeriod,
    EmploymentSector,
    FamilyComposition,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
)
from italian_payroll_engine.run.types import RunKind
from tests.knowledge.italian_payroll_engine.anaste_cases import CCNL
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

pytestmark = pytest.mark.legal_scenario
SCENARIO = "anaste-december-cost"


def _posted(result: PeriodResult, account: str) -> Decimal:
    """Sum postings in one ledger account.

    Returns:
        The amount posted to the account in this run.
    """
    return sum(
        (e.amount for e in result.ledger_entries if e.account == account), Decimal(0)
    )


def test_anaste_december_employer_cost() -> None:
    """Price both December payments and do not schedule a fourteenth."""
    start = date(2026, 12, 1)
    year = PayrollEngine.bundled().calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id=CCNL,
                level_code="4",
                seniority=new_hire(),
                roles=frozenset(),
                employment_period=EmploymentPeriod(start),
                contract_type=Permanent(),
                sector=EmploymentSector.PRIVATE,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(10),
                inail_rate=Decimal(5),
                contractual_funds=frozenset({"sanita_anaste"}),
            ),
            default_facts=PeriodFacts(
                regione="IT-88",
                comune_belfiore="A192",
                family_composition=FamilyComposition(),
            ),
            prior_year=PriorYearTaxFacts(employment_income=Decimal(0)),
            current_year=CurrentYearTaxFacts.employment_only(2026, start),
        )
    )
    regular, thirteenth = year.period_results
    assert regular.run is not None
    assert regular.run.run_kind == RunKind.REGULAR
    assert thirteenth.run is not None
    assert thirteenth.run.run_kind == RunKind.THIRTEENTH
    expected = [
        ("1602.10", "472.80", "8.01", "1.00", "110.66", "2204.57"),
        ("133.51", "39.55", "0.67", "0", "9.22", "182.95"),
    ]
    for result, values in zip((regular, thirteenth), expected, strict=True):
        gross, inps, inail, solidarity, tfr, cost = map(Decimal, values)
        assert result.period_gross == gross
        (premium,) = [
            item.amount
            for item in result.pay_items
            if item.item_id.startswith("inail_")
        ]
        assert premium == inail
        assert _posted(result, "employer_contributions") == inps + inail + solidarity
        assert _posted(result, "tfr_accrual") == tfr
        assert result.period_employer_cost == cost
        assert result.is_employer_cost_complete, result.blockers
