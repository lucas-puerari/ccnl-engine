"""Fiavet signed 2019, pp. 49-50, arts. 120-123, unchanged in 2024.

Art. 120: "dieci per cento della quota oraria della paga base e della contingenza".
Art. 122: "con la maggiorazione del quaranta per cento per lavoro festivo".
Arts. 121 and 123: "una giornata di retribuzione contrattuale senza alcuna
maggiorazione" on weekly rest. Art. 145, p. 56, gives the divisor of 26.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import HolidayWorkEvent
from italian_payroll_engine.inputs import IndividualElement, Weekday
from italian_payroll_engine.working_time.inputs import HolidayWorkKind
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

_AGREEMENT = "agenzie-viaggio-fiavet"
pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


@pytest.mark.parametrize(
    ("rest", "due"),
    [(Weekday.WEDNESDAY, [Decimal("64.64")]), (Weekday.THURSDAY, [])],
    ids=["fourth-on-rest", "ordinary-day"],
)
def test_fourth_of_november_on_its_own_date(rest: Weekday, due: list[Decimal]) -> None:
    """November level 4: 1680.69 / 26 = 64.64 on Wednesday the fourth."""
    result = run("regular", 11, ccnl=_AGREEMENT, weekly_rest_day=rest)
    assert [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("sunday_holiday_")
    ] == due


@pytest.mark.parametrize(
    ("rest", "due"),
    [(Weekday.MONDAY, [Decimal("63.10")]), (Weekday.SUNDAY, [])],
    ids=["easter-monday-on-rest", "easter-monday-off-rest"],
)
def test_paid_holiday_keeps_salary_and_pays_extra_on_rest(
    rest: Weekday, due: list[Decimal]
) -> None:
    """April level 4: full 1640.69 plus 1640.69 / 26 on Easter Monday rest."""
    result = run("regular", 4, ccnl=_AGREEMENT, weekly_rest_day=rest)
    assert amount(result, "base_salary_2026-04-regular") == Decimal("1640.69")
    assert [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("sunday_holiday_")
    ] == due


def test_daily_divisor_sets_the_contractual_holiday_quota() -> None:
    """Signed 2019 p. 56 Art. 145: March level 4, daily quota 1640.69/26."""
    work = load_ccnl(_AGREEMENT).work_rules
    assert work is not None
    assert work.absence_rules is not None
    assert work.absence_rules.daily_divisor_method == "by_26"
    result = run("regular", 4, ccnl=_AGREEMENT, weekly_rest_day=Weekday.MONDAY)
    assert [
        item.amount
        for item in result.pay_items
        if item.item_id.startswith("sunday_holiday_")
    ] == [Decimal("63.10")]


def test_ordinary_sunday_work_with_rest_elsewhere() -> None:
    """March level 4: 1640.69 / 172 x 8 x 10% = 7.63, premium only."""
    event = HolidayWorkEvent(
        date(2026, 3, 8), hours=Decimal(8), kind=HolidayWorkKind.SUNDAY
    )
    result = run(
        "regular",
        3,
        ccnl=_AGREEMENT,
        weekly_rest_day=Weekday.TUESDAY,
        events=(event,),
        employment={
            "individual_elements": (IndividualElement("superminimo", Decimal(100)),)
        },
    )
    assert amount(result, "_evt0") == Decimal("7.63")


def test_worked_holiday_pays_hours_at_one_hundred_forty_percent() -> None:
    """April level 4: 1640.69 / 172 x 8 = 76.31 plus 40% = 30.52."""
    event = HolidayWorkEvent(date(2026, 4, 6), hours=Decimal(8))
    result = run("regular", 4, ccnl=_AGREEMENT, events=(event,))
    assert amount(result, "_evt0_hours") == Decimal("76.31")
    assert amount(result, "_evt0") == Decimal("30.52")
    assert result.period_gross == Decimal("1747.52")


def test_fourth_of_november_worked_pays_hours_without_premium() -> None:
    """November level 4: 1680.69 / 172 x 8 = 78.17 without compensatory rest."""
    event = HolidayWorkEvent(date(2026, 11, 4), hours=Decimal(8))
    result = run(
        "regular",
        11,
        ccnl=_AGREEMENT,
        weekly_rest_day=Weekday.THURSDAY,
        events=(event,),
    )
    assert amount(result, "_evt0_hours") == Decimal("78.17")
    assert result.period_gross == Decimal("1758.86")
