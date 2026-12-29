"""Home-work premiums on signed 2014 art. 56, page 61."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    HomeWorkFacts,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_indispensable_night_and_holiday_hours_on_home_tariffs() -> None:
    """Two night hours: 2 x 1639.71 / 174 x 35% = EUR 6.60."""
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
    ] == [Decimal("6.60")]
    assert [
        item.amount for item in result.pay_items if "home_work_indirect" in item.item_id
    ] == [Decimal("221.45")]
    assert [
        item.amount for item in result.pay_items if "home_work_expenses" in item.item_id
    ] == [Decimal("20.13")]
    assert [
        item.amount for item in result.pay_items if item.item_id.startswith("tfr_")
    ] == [Decimal("68.25")]


@pytest.mark.parametrize("subsector", ["legno", "legno_pmi"])
@pytest.mark.parametrize(
    ("hours", "expected"),
    [
        ({"night_hours": Decimal(2)}, Decimal("6.60")),
        ({"holiday_hours": Decimal(2)}, Decimal("7.54")),
        ({"night_holiday_hours": Decimal(2)}, Decimal("7.54")),
    ],
)
def test_ordinary_home_work_premiums_in_both_wood_sectors(
    subsector: str, hours: dict[str, Decimal], expected: Decimal
) -> None:
    """D: 2 x (1639.71 / 174) x 35% or 40%, rounded to cents."""
    result = commercio_run(
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        roles=frozenset({"lavorante_a_domicilio"}),
        facts=PeriodFacts(
            home_work=HomeWorkFacts(Decimal(1000), **hours), presence_days=15
        ),
    )
    # PMI D is 1650.71: 2 x 1650.71 / 174 x 35% = 6.64;
    # at 40% the same two hours are 7.59.
    if subsector == "legno_pmi":
        expected = Decimal("6.64") if expected == Decimal("6.60") else Decimal("7.59")
    assert (
        sum(
            (
                item.amount
                for item in result.pay_items
                if "home_work_night_holiday" in item.item_id
            ),
            Decimal(0),
        )
        == expected
    )
