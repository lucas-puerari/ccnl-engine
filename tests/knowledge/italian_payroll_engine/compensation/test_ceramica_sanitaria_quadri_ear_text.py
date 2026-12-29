"""Ceramica sanitaria, Cap. VII art. 65 (CCNL 28 July 2014, PDF p. 123).

"Ai lavoratori con la qualifica di quadro sarà corrisposto sotto la voce
'Elemento Aggiuntivo della Retribuzione' un importo mensile pari ad euro
172,00."  Every worker of categoria A is a quadro (p. 112), the others none.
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
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.census("ceramica-sanitaria-stoviglieria-confindustria")

_HIRED = date(2024, 1, 1)


def _run(level: str, run: PayrollRun) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 20),
            employment=Employment(
                ccnl_id="ceramica-sanitaria-stoviglieria-confindustria",
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(60)),
        )
    )


def _ear(result: PeriodResult) -> list[Decimal]:
    return [i.amount for i in result.pay_items if "EAR_QUADRI" in i.item_id]


@pytest.mark.parametrize(
    ("level", "ear"),
    [("A", [Decimal("172.00")]), ("B1", []), ("F", [])],
    ids=["A", "B1", "F"],
)
def test_the_quadri_of_categoria_a_take_172_a_month(
    level: str, ear: list[Decimal]
) -> None:
    """June 2026: 172 EUR on level A only."""
    assert _ear(_run(level, PayrollRun.regular(2026, 6))) == ear


def test_the_ear_enters_the_thirteenth() -> None:
    """A monthly element of the pay: on the tredicesima too."""
    assert _ear(_run("A", PayrollRun.thirteenth(2026, 12))) == [Decimal("172.00")]
