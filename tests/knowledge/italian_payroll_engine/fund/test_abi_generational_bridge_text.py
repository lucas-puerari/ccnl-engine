"""Signed coordinated art. 35(28), PDF p. 77, CNEL 221747.

FOC pays through the employer 25% of earnings lost under an approved
intergenerational part-time arrangement, at most 36 months. Participation,
retirement eligibility and the months actually worked are employer facts.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("bancari-abi")


def test_approved_half_time_generational_bridge_enters_gross() -> None:
    """3A1: 2742.34 / 2 = 1371.17 lost; 25% = EUR 342.79.

    The employer states fund approval, the 36-month window and payable amount
    with BonusEvent; an ordinary half-time worker gets no automatic bridge.
    """
    worker = Employment(
        ccnl_id="bancari-abi",
        level_code="3A1",
        contract_type=Permanent(),
        seniority=SeniorityFact.since(
            date(2024, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        roles=frozenset(),
        weekly_hours=WeeklyHours(Decimal("18.5")),
        full_time_weekly_hours=WeeklyHours(Decimal(37)),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
    )
    ordinary = regular_period(employment=worker, month=6).period_gross
    approved = regular_period(
        employment=worker,
        month=6,
        events=(BonusEvent(date(2026, 6, 15), Decimal("342.79")),),
    ).period_gross
    assert ordinary == Decimal("1371.17")
    assert approved == Decimal("1713.96")
