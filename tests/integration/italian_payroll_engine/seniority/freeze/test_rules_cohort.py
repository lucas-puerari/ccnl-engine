"""CED art. 166: increments only for the staff in service on 31 December 2018.

Stesura of 9 March 2022, p. 106: "La normativa sulla maturazione degli
scatti di anzianità [...] continuerà viceversa ad essere applicata
esclusivamente per il personale in forza al 31-12-2018"; five biennial
increments, 4th level 30 EUR.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

_JANUARY = date(2026, 1, 1)


def _seniority(months: int) -> Decimal:
    result = regular_period(
        employment=Employment(
            ccnl_id="ced-assoced",
            level_code="4",
            seniority=SeniorityFact(months, _JANUARY, SenioritySource.PAYSLIP),
            pension_fund=NoPensionFund(),
            contract_type=Permanent(),
        ),
        current_year=employment_only(),
    )
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("seniority")),
        Decimal(0),
    )


def test_staff_in_service_in_2018_keep_maturing() -> None:
    """100 months of service: four biennial increments of 30 EUR."""
    assert _seniority(100) == Decimal("120.00")


def test_staff_hired_after_2018_have_none() -> None:
    """72 months of service, hired in 2020: no increment."""
    assert _seniority(72) == 0
