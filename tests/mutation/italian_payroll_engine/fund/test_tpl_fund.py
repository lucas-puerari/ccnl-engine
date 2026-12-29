"""Hand oracle: the INPS rates of the TPL companies (Autoferrotranvieri).

The TPL companies are industria, c.s.c. 1.15.01 and 1.15.03 (INPS circ.
27/2016 p. 7), outside the cassa integrazione guadagni: they pay the Fondo
di solidarietà del trasporto pubblico, 0.50% two thirds employer, at every
headcount, but not for the dirigenti (circ. 38/2024 p. 4), in place of the
CIGO and CIGS of the industria rates.  Sickness follows the industria (L.
311/2004 art. 1 c. 148, circ. 102/2005): 2.22% for the operai, nothing for
the impiegati.  Employer: IVS 23.81, CUAF 0.68, NASpI 1.61, Fondo garanzia
0.20, maternità 0.46, fund 0.33333, malattia 2.22 for the operai: 29.31333
operai, 27.09333 impiegati.  Worker: IVS 9.19 plus the fund 0.16667.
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
    PeriodResult,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 1, 1)


def _run(headcount: int, category: WorkerCategory, year: int = 2026) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, 6),
            payment_date=date(year, 6, 27),
            employment=Employment(
                ccnl_id="autoferrotranvieri-internavigatori",
                level_code="140",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                category=category,
            ),
            employer=EmployerProfile(headcount=Headcount(headcount)),
        )
    )


def _rates(result: PeriodResult) -> dict[str, Decimal]:
    return {c.name: c.rate for c in result.contribution_breakdown.components}


@pytest.mark.parametrize("year", [2026, 2027])
@pytest.mark.parametrize("headcount", [5, 15, 50, 300])
@pytest.mark.parametrize(
    ("category", "employer"),
    [
        (WorkerCategory.OPERAIO, Decimal("0.2931333")),
        (WorkerCategory.IMPIEGATO, Decimal("0.2709333")),
    ],
)
def test_the_fund_replaces_the_cigo_and_the_cigs_at_every_headcount(
    headcount: int, category: WorkerCategory, employer: Decimal, year: int
) -> None:
    """The same industria rates with the fund at every size; no CIGO, no CIGS."""
    rates = _rates(_run(headcount, category, year))

    assert rates["ivs_employee"] == Decimal("0.0919")
    assert rates["non_ivs_employee"] == Decimal("0.0016667")
    assert rates["ivs_employer"] == Decimal("0.2381")
    assert rates["ivs_employer"] + rates["non_ivs_employer"] == employer
