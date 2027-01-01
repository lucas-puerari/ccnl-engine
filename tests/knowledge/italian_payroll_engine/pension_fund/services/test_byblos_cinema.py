"""Byblos on the CCNL Esercizi cinematografici, on twelve monthly payments.

Art. 43: "una contribuzione percentuale mensile per 12 mensilità annue a
carico delle aziende ed una contribuzione percentuale mensile per 12
mensilità annue a carico del lavoratore dell'1% della retribuzione
contrattuale".

Level 3 in January 2026, seniority since 1 January 2022: 1405.55 minimum
(verbale of 12 February 2026) + two scatti of 16.34 = 1438.23.  Employer and
employee 1% = 14.3823 -> 14.38; solidarity 10% of 14.38 = 1.438 -> 1.44.
The tredicesima and the quattordicesima owe none.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import CompetenceYearPlan, Employment
from italian_payroll_engine.inputs import (
    PensionFundEnrolment,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import (
    EMPLOYER,
    ENGINE,
    regular_period,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.legal_scenario

_EMPLOYMENT = Employment(
    ccnl_id="esercizi-cinematografici-anec",
    level_code="3",
    seniority=SeniorityFact.since(date(2022, 1, 1), SenioritySource.EMPLOYER_RECORDS),
    pension_fund=PensionFundEnrolment("BYBLOS", Decimal("0.01"), tfr_to_fund=True),
    contract_type=Permanent(),
)


def _entry(result: PeriodResult, account: str) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account == account),
        Decimal(0),
    )


@pytest.mark.census("esercizi-cinematografici-anec")
def test_monthly_payment_on_the_minimum_and_the_scatti() -> None:
    """1438.23 x 1% = 14.38 employer and employee, 1.44 solidarity."""
    result = regular_period(employment=_EMPLOYMENT, current_year=employment_only())
    (decision,) = [
        d for d in result.decisions if d.capability == "pension_fund_contribution"
    ]
    assert decision.inputs["base"] == Decimal("1438.23")
    assert _entry(result, "pension_fund_employer") == Decimal("14.38")
    assert _entry(result, "pension_fund_employee") == Decimal("14.38")
    assert decision.inputs["solidarity"] == Decimal("1.44")


def test_extra_months_owe_none() -> None:
    """12 mensilità: the extra-month runs have a zero base."""
    year = ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=_EMPLOYMENT,
            employer=EMPLOYER,
            current_year=employment_only(),
        )
    )
    extra = [
        r
        for r in year.period_results
        if r.run is not None and r.run.run_kind in {"thirteenth", "fourteenth"}
    ]
    assert len(extra) == 2
    for result in extra:
        (decision,) = [
            d for d in result.decisions if d.capability == "pension_fund_contribution"
        ]
        assert decision.reason_code == "enrolled"
        assert decision.inputs["base"] == 0
        assert _entry(result, "pension_fund_employer") == 0
        assert _entry(result, "pension_fund_employee") == 0
