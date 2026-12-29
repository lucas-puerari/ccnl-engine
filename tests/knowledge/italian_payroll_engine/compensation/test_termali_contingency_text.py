"""Aziende termali art. 83 (CCNL of 8 October 2024, PDF p. 69): the contingenza.

The indennità di contingenza of art. 83: 1SA 531.96, 1SB 531.38, 1 528.99,
2 521.47, 3 516.42, 4S 515.01, 4 514.86, 5 513.32, 6 510.89.  A level 4
worker in March 2026 is paid 514.86 beside the minimo and the EDR.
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

pytestmark = pytest.mark.census("aziende-termali-federterme")

_TERMALI = "aziende-termali-federterme"
_TABLE = {
    "1SA": "531.96",
    "1SB": "531.38",
    "1": "528.99",
    "2": "521.47",
    "3": "516.42",
    "4S": "515.01",
    "4": "514.86",
    "5": "513.32",
    "6": "510.89",
}


@pytest.mark.parametrize("level", list(_TABLE), ids=list(_TABLE))
def test_the_contingenza_of_each_level(level: str) -> None:
    """The amount of art. 83 for the level."""
    (found,) = [lv for lv in load_ccnl(_TERMALI).levels if lv.code == level]
    (allowance,) = [a for a in found.fixed_allowances if a.code == "CONTINGENZA"]
    assert allowance.monthly.value_at(date(2026, 3, 1)) == Decimal(_TABLE[level])


def test_the_contingenza_is_paid_every_month() -> None:
    """Level 4, March 2026: 514.86 on the payslip."""
    hired = date(2025, 1, 1)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=_TERMALI,
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    paid = [
        i.amount
        for i in result.pay_items
        if i.item_id.startswith("allowance_CONTINGENZA")
    ]
    assert paid == [Decimal("514.86")]
