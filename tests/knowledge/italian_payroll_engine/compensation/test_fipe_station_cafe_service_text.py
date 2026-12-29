"""The caffè ristoratori of the FS stations, art. 238 of the Pubblici esercizi.

CCNL of 8 February 2018, art. 238 (PDF p. 161, page image): the concessions
have as a condition "il riconoscimento, a tutti gli effetti, al personale
dipendente, dell'anzianità di servizio prestato in via continuativa nello
stesso caffè ristoratore o anche in continuità di rapporto di lavoro con lo
stesso concessionario presso altro caffè ristoratore di stazione F.S.".

A level 4 taken on by the new concessionaire on 1 January 2026, in the same
station café since 1 June 2015.  Art. 182 (pp. 126-127): a scatto of 33.05
each four years.  Eleven years in June 2026 are two scatti, 66.10; the five
months with the new employer alone are none.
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
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_TAKEN_ON = date(2026, 1, 1)


def _scatti(since: date) -> list[Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 26),
            employment=Employment(
                ccnl_id="pubblici-esercizi-fipe-angem",
                level_code="4",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_TAKEN_ON),
                seniority=SeniorityFact.since(since, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    return [i.amount for i in result.pay_items if i.kind == "seniority_earning"]


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_service_with_the_former_concessionaire_counts() -> None:
    """Two scatti from 2015; none from the hire of the new employer."""
    assert _scatti(date(2015, 6, 1)) == [Decimal("66.10")]
    assert sum(_scatti(_TAKEN_ON)) == 0
