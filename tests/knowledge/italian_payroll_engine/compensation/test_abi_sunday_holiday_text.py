"""Signed coordinated ABI arts. 59(4), 114(15), PDF pp. 152, 271."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.support import (
    EMPLOYER,
    ENGINE,
    regular_period,
)

pytestmark = pytest.mark.census("bancari-abi")


def _april(*, banked: bool = False) -> Decimal:
    worker = Employment(
        ccnl_id="bancari-abi",
        level_code="3A1",
        contract_type=Permanent(),
        seniority=SeniorityFact.since(
            date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        roles=frozenset(),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
    )
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2027, 4),
            payment_date=date(2027, 4, 27),
            employment=worker,
            employer=EMPLOYER,
            facts=PeriodFacts(holidays_as_permit=("04-25",) if banked else ()),
        )
    )
    return sum(amounts(result, "sunday_holiday"), Decimal(0))


def test_april_25_on_sunday_pays_a_day_unless_banked_by_agreement() -> None:
    """2027-04-25 is Sunday; 2,742.34 * 13 / 360 = EUR 99.03.

    If the worker and employer agree to a substitute day, the extra cash is
    zero. The actual day of leave is scheduled separately by the employer.
    """
    assert _april() == Decimal("99.03")
    assert _april(banked=True) == 0


def test_ordinary_month_not_paid_a_sunday_holiday_without_a_coincidence() -> None:
    """No listed April 2026 holiday is a Sunday: no extra day is owed."""
    result = regular_period(ccnl_id="bancari-abi", level_code="3A1", month=4)
    assert sum(amounts(result, "sunday_holiday"), Decimal(0)) == 0
