"""Logistica art. 50, Priamo on the monthly pay (pp. 63-64, page image).

"1% a carico dell'azienda, calcolato sugli elementi della retribuzione
mensile composta da minimo tabellare conglobato, EPA, scatti di anzianità,
superminimi, eventuale terzo elemento [...], eventuale indennità di mensa
[...], indennità di funzione per i quadri; 1% a carico del lavoratore".

The contribution is on the monthly pay: none on the tredicesima and the
quattordicesima.  Level 3, June 2026: 1% of 1956.54 (the minimo with the EPA,
1946.84, and the EDR of 2021, 9.70, in the TFR base of the month) is 19.57 a
side, 1.96 of INPS solidarity.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from ccnl_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from ccnl_engine.pension_fund.inputs import PensionFundEnrolment

_HIRED = date(2025, 1, 1)


def _pension(run: PayrollRun, paid: date) -> dict[str, Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=paid,
            employment=Employment(
                ccnl_id="logistica-trasporto-confetra",
                level_code="3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=PensionFundEnrolment(
                    "PRIAMO", Decimal("0.01"), tfr_to_fund=True
                ),
                tfr_treasury_fund=False,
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
    """June 2026: 19.57 from each side, 1.96 to INPS."""
    assert _pension(PayrollRun.regular(2026, 6), date(2026, 6, 26)) == {
        "pension_fund_employee": Decimal("19.57"),
        "pension_fund_employer": Decimal("19.57"),
        "pension_solidarity": Decimal("1.96"),
    }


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
