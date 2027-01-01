"""Turismo art. 13 c. 10: the facts the guarantee element of November 2027 reads.

The days worked in 2026 less the unpaid absence days (c. 5), the treatments
granted after 1 July 2024 (c. 8) and how the employer settles it (cc. 10,
11, 13): the first two block when not stated, the settlement is paid in cash
with a notice.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent
from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_CCNLS = ("turismo-federalberghi", "turismo-federalberghi-alberghi-minori")
_CODES = (
    "pay_above_ccnl_unknown",
    "unpaid_absence_days_unknown",
    "guarantee_element_settlement_unstated",
)


def _november(
    ccnl_id: str, prior: PriorYearTaxFacts, options: dict[str, str]
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, 11),
            payment_date=date(2027, 11, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="4",
                seniority=new_hire(2025),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2025, 1, 1)),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), second_level_premium=False, options=options
            ),
            facts=PeriodFacts(regione="IT-25", comune_belfiore="A005"),
            prior_year=prior,
        )
    )


@pytest.mark.parametrize("ccnl_id", _CCNLS)
def test_unstated_facts_are_named(ccnl_id: str) -> None:
    """Nothing stated: the two amounts block, the settlement is a notice."""
    result = _november(ccnl_id, PriorYearTaxFacts(), {})
    issues = {i.code: i.blocks for i in result.issues if i.code in _CODES}
    assert issues == dict(zip(_CODES, (True, True, False), strict=True))


@pytest.mark.parametrize("ccnl_id", _CCNLS)
def test_stated_facts_pay_the_element(ccnl_id: str) -> None:
    """All stated: level 4, 140 in cash with the November pay, no issue."""
    prior = PriorYearTaxFacts(pay_above_ccnl=Decimal(0), unpaid_absence_days=0)
    result = _november(ccnl_id, prior, {"guarantee_element": "cash"})
    assert not [i for i in result.issues if i.code in _CODES]
    bonus = [i.amount for i in result.pay_items if i.kind == "bonus_earning"]
    assert bonus == [Decimal("140.00")]
