"""Logistica, art. 50 of the cooperative section: the fund of the drivers.

Testo unico of 25 September 2025 (PDF 99d743d09249), p. 102: "per il personale
viaggiante iscritto alla previdenza complementare Previdenza Cooperativa, il
contributo a carico del datore di lavoro è aumentato di 0,5% rispetto a quanto
previsto all'art.50 della parte generale", which is 1% a side; "Per i
lavoratori di nuova adesione dopo il 1°gennaio 2025 e con età inferiore ai 35
anni compiuti, la contribuzione a carico del datore di lavoro [...] è elevata
di un ulteriore 0,2%".

Level B3, June 2026: 1,970.37 of minimo and 40.00 of EPA, 2,010.37.  The
worker pays 1%, 20.10; the firm 1.5%, 30.16, or 1.7%, 34.18; INPS takes 10%
of the share of the firm, 3.02 or 3.42.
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
    PeriodInput,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment

_HIRED = date(2026, 1, 1)


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@pytest.mark.parametrize(
    ("young", "employer", "solidarity"),
    [(False, "30.16", "3.02"), (True, "34.18", "3.42")],
    ids=["one-and-a-half", "joined-before-35"],
)
def test_the_firm_pays_more_for_a_driver(
    young: bool,
    employer: str,
    solidarity: str,
) -> None:
    """The worker at 1% in both cases, the firm at 1.5% or 1.7%."""
    run = PayrollRun.regular(2026, 6)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, 6, 26),
            employment=Employment(
                ccnl_id="logistica-trasporto-confetra-viaggiante",
                roles=frozenset(),
                level_code="B3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=PensionFundEnrolment(
                    "PREVIDENZA_COOPERATIVA",
                    Decimal("0.01"),
                    tfr_to_fund=True,
                    young_member=young,
                ),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    paid = {
        i.item_id.removesuffix(f"_{run.run_id}"): i.amount
        for i in result.pay_items
        if i.item_id.startswith("pension_") and i.amount
    }

    assert paid == {
        "pension_fund_employee": Decimal("20.10"),
        "pension_fund_employer": Decimal(employer),
        "pension_solidarity": Decimal(solidarity),
    }
