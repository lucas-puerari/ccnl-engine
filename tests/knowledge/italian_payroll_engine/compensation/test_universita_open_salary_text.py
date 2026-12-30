"""Operative university salary and caller-stated awards from the signed texts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import IndividualElement, WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
    march_run,
)

pytestmark = pytest.mark.census("universita-aran")
_ID = "universita-aran"
_CATEGORY = WorkerCategory.IMPIEGATO


@pytest.mark.parametrize(
    ("level", "annual", "monthly"),
    [
        ("CEL", "18985.52", "1582.13"),
        ("OPERATORE", "22299.67", "1858.31"),
        ("COLLABORATORE", "23399.88", "1949.99"),
        ("FUNZIONARIO", "26694.39", "2224.53"),
        ("ELEVATA_PROFESSIONALITA", "30030.69", "2502.56"),
    ],
)
def test_operative_area_and_cel_salary(level: str, annual: str, monthly: str) -> None:
    """2025-2027 art. 8 p. 7, table B2 p. 19: annual / 12, plus month 13.

    Annual rates have fractional cents when divided by twelve; the monthly
    tables pay the nearest cent, for example 23,399.88 / 12 = 1,949.99.
    """
    assert (Decimal(annual) / 12).quantize(Decimal("0.01")) == Decimal(monthly)
    result = march_run(_ID, level, _CATEGORY)
    assert [
        item.amount for item in result.pay_items if item.kind == "base_salary_earning"
    ] == [Decimal(monthly)]


def test_locally_determined_performance_and_hardship_awards() -> None:
    """2019-2021 art. 81(3)(e),(f) p. 96: local criteria set the sums.

    If the university awards EUR 120 for performance and EUR 35 for arduous
    work, the caller reports EUR 155; no national fixed bonus is implied.
    """
    plain = march_run(_ID, "COLLABORATORE", _CATEGORY)
    awarded = march_run(
        _ID,
        "COLLABORATORE",
        _CATEGORY,
        BonusEvent(date(2026, 3, 10), Decimal("120.00")),
        BonusEvent(date(2026, 3, 11), Decimal("35.00")),
    )
    assert awarded.period_gross - plain.period_gross == Decimal("155.00")


def test_cel_contract_for_250_annual_hours_scales_monthly_pay() -> None:
    """2019-2021 art. 91(3) p. 107: 500 usual, minimum 250 contracted.

    A 250-hour contract is half of 500: 18 of 36 weekly equivalent hours;
    table B2 p. 19 gives EUR 1,582.13, half is EUR 791.07 rounded.
    """
    result = commercio_run(
        ccnl_id=_ID,
        level_code="CEL",
        category=_CATEGORY,
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "base_salary_earning"
    ] == [Decimal("791.07")]


def test_formally_quantified_higher_duties_difference() -> None:
    """2006-2009 art. 24(3),(5) p. 20: formal assignment states the gap.

    For a month with no additional accessory differential, 2025-2027 B2
    p. 19: Collaboratori 23,399.88 / 12 less Operatori 22,299.67 / 12,
    using the published monthly amounts, is 1,949.99 - 1,858.31 = 91.68.
    The caller states the full assigned differential, including any accessory
    difference if applicable, for the months of the formal assignment.
    """
    plain = march_run(_ID, "OPERATORE", _CATEGORY)
    assigned = march_run(
        _ID,
        "OPERATORE",
        _CATEGORY,
        elements=(IndividualElement("formal_higher_duties", Decimal("91.68")),),
    )
    assert gross_before_public_tfr(assigned) - gross_before_public_tfr(
        plain
    ) == Decimal("91.68")
