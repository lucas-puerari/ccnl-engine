"""Agenzie marittime art. 42 bis and the renewal of 13 September 2024: the Cassa Mutua.

Art. 42 bis (CCNL of 30 July 2021, p. 42): "€ 168,00 all'anno per
lavoratore (oltre al contributo di solidarietà 10%) da pagarsi mensilmente
(€ 14,00 * 12 mesi)", raised by 3, 2 and 2 euro in 2012-2014: 21 euro.  The
renewal (p. 11): "Con decorrenza dal 4° trimestre 2024 l'importo versato a
favore della cassa mutua viene aumentato di €. 5 mensili": 26 euro, and
2.60 of solidarity contribution.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.census("agenzie-marittime-i481")

_HIRED = date(2020, 1, 1)


def test_twenty_six_euro_a_month_in_2026() -> None:
    """26 euro from the employer and 10% of solidarity contribution."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="agenzie-marittime-i481",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    posted = {
        e.entry_id.rsplit("_", 1)[-1]: e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith("cassa_mutua_")
    }
    assert posted == {"er": Decimal("26.00"), "solidarity": Decimal("2.60")}


@pytest.mark.parametrize(
    ("day", "amount"),
    [(date(2014, 1, 1), "21"), (date(2024, 9, 30), "21"), (date(2024, 10, 1), "26")],
    ids=["2014", "before-the-renewal", "fourth-quarter-2024"],
)
def test_the_amount_by_date(day: date, amount: str) -> None:
    """21 euro from 2014, 26 from the fourth quarter of 2024."""
    (fund,) = load_ccnl("agenzie-marittime-i481").parameters.health_funds
    assert fund.employer is not None
    assert fund.employer.monthly is not None
    assert fund.employer.monthly.value_at(day) == Decimal(amount)
