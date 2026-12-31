"""Sanità 2016-2018 Art. 68 c. 7, PDF p. 81; daily quota in 2022-2024 Art. 59 c. 3."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun, PeriodFacts
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent, BonusEvent
from italian_payroll_engine.extra_month.services import run_accrual
from italian_payroll_engine.inputs import EmploymentPeriod, IndividualElement
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)
from tests.knowledge.italian_payroll_engine.sanita_cases import run

pytestmark = pytest.mark.census("sanita-aran")


@pytest.mark.parametrize(
    ("start", "end", "days", "hours", "deduction", "gross"),
    [(1, 31, None, 156, "1259.92", "1128.29"), (9, 10, 2, 12, "96.92", "2291.29")],
    ids=["full-month", "two-payable-days"],
)
def test_criminal_suspension_preserves_half_tabular_ria_and_family_allowance(
    start: int, end: int, days: int | None, hours: int, deduction: str, gross: str
) -> None:
    """Ordinary pay 2298.21 plus 50 RIA; indemnity 2076.58/2 + 50 = 1088.29.

    Deduct all 1259.92 for March, or 1259.92 x 2/26 = 96.92 for two days.
    Add the separate 40 family allowance to the resulting 1088.29 or 2251.29.
    """
    suspension = AbsenceEvent(
        date(2026, 3, start),
        Decimal(hours),
        end_date=date(2026, 3, end),
        working_days=days,
        reason="criminal_case_suspension",
        ria_monthly=Decimal(50),
    )
    family = BonusEvent(date(2026, 3, 10), Decimal(40), kind="family_allowance")
    result = run(
        3, suspension, family, elements=(IndividualElement("ria", Decimal(50)),)
    )

    assert result.unpaid_absence_deduction == Decimal(deduction)
    assert gross_before_public_tfr(result, paid=True) == Decimal(gross)
    assert {i.kind for i in result.pay_items} >= {"family_allowance_earning"}


def test_suspension_reduces_march_rateo_without_cancelling_it() -> None:
    """Art. 60 c. 6 PDF p. 88: one month at half pay costs half a rateo.

    Keep 11.5/12 x EUR 2,174.27 = EUR 2,083.68 for the year, not the entire
    EUR 2,174.27 or only 11/12 = EUR 1,993.08.
    """
    suspension = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(156),
        end_date=date(2026, 3, 31),
        reason="criminal_case_suspension",
        ria_monthly=Decimal(0),
    )
    payment = date(2026, 12, 27)
    contract = load_ccnl("sanita-aran")
    employment = EmploymentPeriod(date(2026, 1, 1))
    thirteenth = PayrollRun.thirteenth(2026, 12)
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(2026, 12),
        payment_date=payment,
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        run=thirteenth,
        employment_period=employment,
        events=(suspension,),
    )
    accrual = run_accrual(request, contract, payment)
    assert accrual is not None
    assert round(accrual.fraction * Decimal("2174.27"), 2) == Decimal("2083.68")
    paid_in_december = commercio_run(
        month=12,
        run=thirteenth,
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        roles=frozenset({"infermiere"}),
        employment_period=employment,
        facts=PeriodFacts(thirteenth_reduced_ratei=Decimal("0.5")),
    )
    assert gross_before_public_tfr(paid_in_december) == Decimal("2083.68")
