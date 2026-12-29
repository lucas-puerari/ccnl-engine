"""University payroll clauses in signed 2008 and 2024 agreements."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    BonusEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import (
    IndividualElement,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    march_run,
)

pytestmark = pytest.mark.census("universita-aran")
_ID = "universita-aran"
_CATEGORY = WorkerCategory.IMPIEGATO


def test_denied_banked_rest_is_paid_when_authorized_hours_are_reported() -> None:
    """2008 art. 27(1-3), pp. 22-23: denied rest after March pays hours.

    2026 table B4 p. 21: two daytime Funzionari hours at EUR 19.04
    each give EUR 38.08 in April; unused rest alone creates no cash.
    """
    ordinary = commercio_run(
        month=4, ccnl_id=_ID, level_code="FUNZIONARIO", category=_CATEGORY
    )
    paid = commercio_run(
        OvertimeEvent(date(2026, 4, 10), Decimal(2), kind=OvertimeKind.WEEKDAY),
        month=4,
        ccnl_id=_ID,
        level_code="FUNZIONARIO",
        category=_CATEGORY,
    )
    assert paid.period_gross - ordinary.period_gross == Decimal("38.08")


def test_part_time_is_available_at_each_area() -> None:
    """2008 art. 21(1), p. 17: all four staff areas allow part time.

    2026 table B2, p. 22: annual area pay / 12 at half 36 hours is
    EUR 929.16, 975.00, 1,112.27 and 1,251.28 per month, respectively.
    """
    pattern = WorkPattern(
        weekday_hours=(
            Decimal("3.6"),
            Decimal("3.6"),
            Decimal("3.6"),
            Decimal("3.6"),
            Decimal("3.6"),
            Decimal(0),
            Decimal(0),
        )
    )
    for level, monthly_half in (
        ("OPERATORE", "929.16"),
        ("COLLABORATORE", "975.00"),
        ("FUNZIONARIO", "1112.27"),
        ("ELEVATA_PROFESSIONALITA", "1251.28"),
    ):
        result = commercio_run(
            ccnl_id=_ID,
            level_code=level,
            category=_CATEGORY,
            work_pattern=pattern,
            weekly_hours=WeeklyHours(Decimal(18)),
            full_time_weekly_hours=WeeklyHours(Decimal(36)),
        )
        assert [
            item.amount
            for item in result.pay_items
            if item.kind == "base_salary_earning"
        ] == [Decimal(monthly_half)]


def test_part_time_halves_collaborator_fixed_monthly_pay() -> None:
    """2024 art. 109(10), p. 132; 2026 table B2 p. 22.

    Collaboratori EUR 23,399.88 / 12 = 1,949.99 monthly; 18/36 hours
    gives EUR 975.00 after cent rounding.
    """
    pattern = WorkPattern(
        weekday_hours=(
            Decimal("3.6"),
            Decimal("3.6"),
            Decimal("3.6"),
            Decimal("3.6"),
            Decimal("3.6"),
            Decimal(0),
            Decimal(0),
        )
    )
    result = commercio_run(
        ccnl_id=_ID,
        level_code="COLLABORATORE",
        category=_CATEGORY,
        work_pattern=pattern,
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "base_salary_earning"
    ] == [Decimal("975.00")]


def test_ep_result_award_is_paid_at_the_locally_assessed_amount() -> None:
    """2008 art. 76(4), p. 53, retained by 2024 art. 88(11), p. 105.

    A locally assessed annual result of 10% of EUR 3,900 position pay
    is EUR 390, paid as an awarded event, not an automatic monthly wage.
    """
    position = (IndividualElement("ep_position", Decimal("300.00")),)
    ordinary = march_run(_ID, "ELEVATA_PROFESSIONALITA", _CATEGORY, elements=position)
    awarded = march_run(
        _ID,
        "ELEVATA_PROFESSIONALITA",
        _CATEGORY,
        BonusEvent(date(2026, 3, 10), Decimal("390.00")),
        elements=position,
    )
    assert awarded.period_gross - ordinary.period_gross == Decimal("390.00")
