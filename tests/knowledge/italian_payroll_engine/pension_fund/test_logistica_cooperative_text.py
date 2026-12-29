"""Logistica art. 50 c. 2, Previdenza Cooperativa for the cooperative firms.

Testo unico of 25 September 2025 (PDF 99d743d09249), pp. 63-64: "1% a carico
dell'azienda, calcolato sugli elementi della retribuzione mensile composta da
minimo tabellare conglobato, EPA, scatti di anzianità, superminimi [...]; 1%
a carico del lavoratore [...]  Per le confederazioni cooperative trova
applicazione esclusivamente il Fondo pensionistico complementare “Previdenza
Cooperativa”".  The clause changes the fund, not the shares.

Level 3, June 2026: 1% of 1,946.84 (1,916.84 and 30.00) is 19.47 a side,
1.95 of INPS solidarity, none on the tredicesima.  At 2% the worker pays
38.94, the firm the same 19.47.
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

_LOGISTICA = "logistica-trasporto-confetra"

_HIRED = date(2026, 1, 1)
_JUNE = (PayrollRun.regular(2026, 6), date(2026, 6, 26))
_THIRTEENTH = (PayrollRun.thirteenth(2026, 12), date(2026, 12, 16))


def _pension(run: tuple[PayrollRun, date], rate: str = "0.01") -> dict[str, Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run[0],
            payment_date=run[1],
            employment=Employment(
                ccnl_id=_LOGISTICA,
                roles=frozenset(),
                level_code="3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=PensionFundEnrolment(
                    "PREVIDENZA_COOPERATIVA", Decimal(rate), tfr_to_fund=True
                ),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    return {
        i.item_id.removesuffix(f"_{run[0].run_id}"): i.amount
        for i in result.pay_items
        if i.item_id.startswith("pension_") and i.amount
    }


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_monthly_pay_pays_one_percent_a_side() -> None:
    """June 2026: 19.47 from each side, 1.95 to INPS."""
    assert _pension(_JUNE) == {
        "pension_fund_employee": Decimal("19.47"),
        "pension_fund_employer": Decimal("19.47"),
        "pension_solidarity": Decimal("1.95"),
    }


@pytest.mark.census("logistica-trasporto-confetra")
def test_a_higher_rate_of_the_worker_leaves_the_firm_at_one_percent() -> None:
    """2% of 1,946.84 is 38.94 from the worker."""
    pension = _pension(_JUNE, "0.02")

    assert pension["pension_fund_employee"] == Decimal("38.94")
    assert pension["pension_fund_employer"] == Decimal("19.47")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_tredicesima_pays_nothing() -> None:
    """The base is the 'retribuzione mensile'."""
    assert _pension(_THIRTEENTH) == {}
