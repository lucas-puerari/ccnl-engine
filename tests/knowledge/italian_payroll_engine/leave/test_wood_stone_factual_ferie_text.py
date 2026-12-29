"""Check eight-hour leave pay against the factual monthly wage in art. 41."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import LeaveBucket
from italian_payroll_engine.inputs import EmploymentPeriod, LeaveBalance, WorkerCategory
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_factual_pay_for_one_unused_eight_hour_day() -> None:
    """One carried day pays eight hours at the factual hourly rate."""
    paid = commercio_run(
        month=1,
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 1, 31)),
        individual_elements=(IndividualElement("factual_allowance", Decimal(174)),),
        opening=fresh_tax_year(
            2026,
            leave_balances=(
                LeaveBalance(LeaveBucket.FERIE, 2025, Decimal(12), Decimal(0)),
            ),
        ),
    )
    ferie = sum(
        (
            item.amount
            for item in paid.pay_items
            if item.item_id.startswith("leave_ferie")
        ),
        Decimal(0),
    )
    assert ferie == Decimal("222.37")  # (1 + 20 / 12) * 8 * 1,813.71 / 174
