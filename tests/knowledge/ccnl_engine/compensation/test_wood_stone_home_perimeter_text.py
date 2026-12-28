"""Home-work premiums on signed 2014 art. 56, page 61."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PeriodFacts
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.inputs import EmploymentPeriod, HomeWorkFacts, WorkerCategory
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_indispensable_night_and_holiday_hours_on_home_tariffs() -> None:
    """Two night hours: 2 x 1639.71 / 174 x 50% = EUR 9.42."""
    result = commercio_run(
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        roles=frozenset({"lavorante_a_domicilio"}),
        facts=PeriodFacts(
            home_work=HomeWorkFacts(Decimal(1000), night_hours=Decimal(2)),
            presence_days=15,
        ),
    )
    assert [
        item.amount
        for item in result.pay_items
        if "home_work_night_holiday" in item.item_id
    ] == [Decimal("9.42")]
    assert [
        item.amount for item in result.pay_items if "home_work_indirect" in item.item_id
    ] == [Decimal("222.07")]
    assert [
        item.amount for item in result.pay_items if "home_work_expenses" in item.item_id
    ] == [Decimal("20.19")]
    assert [
        item.amount for item in result.pay_items if item.item_id.startswith("tfr_")
    ] == [Decimal("68.44")]
