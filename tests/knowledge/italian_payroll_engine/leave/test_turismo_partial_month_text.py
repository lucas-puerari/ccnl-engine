"""Turismo art. 225 c. 1, 2010 text p. 183 (OCR corrected).

"ai soli fini della determinazione dei ratei di tredicesima, quattordicesima,
ferie e permessi, i giorni lavorati - determinati in ventiseiesimi - relativi
alle frazioni di mese non interamente lavorato, daranno diritto alla
maturazione di un ugual numero di ventiseiesimi di un rateo di tredicesima,
quattordicesima, ferie e permessi."

Level 4, hired Monday 16 March 2026, leaving 30 April: March has 14 working
days from Monday to Saturday, 14/26 of a rateo.
- March: ferie 26 / 12 x 14 / 26 = 1.1667 days; permits 104 / 12 x 14 / 26
  = 4.6667 hours;
- April, whole: ferie 3.3333 days paid 3.3333 x 1660.69 / 26 = 212.91;
  permits 13.3333 hours paid 13.3333 x 1660.69 / 172 = 128.74; the 13th
  and the 14th 1660.69 / 12 x (1 + 14 / 26) = 212.91 each.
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
    PeriodFacts,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 3, 16)
_CENT = Decimal("0.0001")


@pytest.mark.census("turismo-federalberghi")
def test_a_partial_month_accrues_in_twenty_sixths() -> None:
    """March 14/26 of a rateo; the April termination pays ferie and permits."""
    year = PayrollEngine.bundled().calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, date(2026, 4, 30)),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            prior_year=PriorYearTaxFacts(employment_income=Decimal(0)),
            default_facts=PeriodFacts(),
        )
    )
    march, april = year.period_results

    assert [
        (b.bucket.value, b.accrued.quantize(_CENT)) for b in march.leave_balances
    ] == [
        ("ferie", Decimal("1.1667")),
        ("rol", Decimal("4.6667")),
    ]
    paid = {
        item.item_id.split("_2026")[0]: item.amount
        for item in april.pay_items
        if item.kind in {"leave_settlement_item", "extra_month_item"}
        or item.item_id.startswith("extra_month_")
    }
    assert paid == {
        "leave_ferie": Decimal("212.91"),
        "leave_rol": Decimal("128.74"),
        "extra_month_thirteenth": Decimal("212.91"),
        "extra_month_fourteenth": Decimal("212.91"),
    }
