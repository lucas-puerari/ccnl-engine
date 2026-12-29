"""Logistica art. 50, Priamo on the monthly pay (pp. 63-64, page image).

"1% a carico dell'azienda, calcolato sugli elementi della retribuzione
mensile composta da minimo tabellare conglobato, EPA, scatti di anzianità,
superminimi, eventuale terzo elemento [...], eventuale indennità di mensa
[...], indennità di funzione per i quadri; 1% a carico del lavoratore".

The contribution is on the monthly pay: none on the tredicesima and the
quattordicesima.  The base sums the listed elements: the EDRs of 2011 and
2021 stay out.  Level 3, June 2026: 1% of 1946.84 (the minimo 1916.84 and
the EPA 30.00; not the EDR of 2021, 9.70) is 19.4684 = 19.47 a side, 1.95 of
INPS solidarity; a superminimo of 100.00 adds 1.00 a side.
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
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment

pytestmark = pytest.mark.census("logistica-trasporto-confetra")

_HIRED = date(2025, 1, 1)


def _pension(
    run: PayrollRun, paid: date, elements: tuple[IndividualElement, ...] = ()
) -> dict[str, Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=paid,
            employment=Employment(
                ccnl_id="logistica-trasporto-confetra",
                roles=frozenset(),
                level_code="3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=PensionFundEnrolment(
                    "PRIAMO", Decimal("0.01"), tfr_to_fund=True
                ),
                tfr_treasury_fund=False,
                individual_elements=elements,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    return {
        i.item_id.removesuffix(f"_{run.run_id}"): i.amount
        for i in result.pay_items
        if i.item_id.startswith("pension_")
    }


def test_the_monthly_pay_pays_one_percent_a_side() -> None:
    """June 2026: 19.47 from each side, 1.95 to INPS."""
    assert _pension(PayrollRun.regular(2026, 6), date(2026, 6, 26)) == {
        "pension_fund_employee": Decimal("19.47"),
        "pension_fund_employer": Decimal("19.47"),
        "pension_solidarity": Decimal("1.95"),
    }


def test_a_superminimo_enters_the_base() -> None:
    """A superminimo of 100.00: 1% of 2046.84 = 20.47 a side."""
    superminimo = IndividualElement(code="superminimo", monthly=Decimal("100.00"))
    pension = _pension(PayrollRun.regular(2026, 6), date(2026, 6, 26), (superminimo,))

    assert pension["pension_fund_employee"] == Decimal("20.47")
    assert pension["pension_fund_employer"] == Decimal("20.47")


@pytest.mark.parametrize(
    ("run", "paid"),
    [
        (PayrollRun.fourteenth(2026, 6), date(2026, 7, 10)),
        (PayrollRun.thirteenth(2026, 12), date(2026, 12, 16)),
    ],
    ids=["fourteenth", "thirteenth"],
)
def test_the_extra_months_pay_nothing(run: PayrollRun, paid: date) -> None:
    """The extra months are not part of the monthly pay."""
    assert set(_pension(run, paid).values()) <= {Decimal(0)}
