"""University overtime and locally awarded position pay, signed CCNL pages."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import BonusEvent, OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import IndividualElement, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    gross_before_public_tfr,
    march_run,
)

pytestmark = pytest.mark.census("universita-aran")
_ID = "universita-aran"
_CATEGORY = WorkerCategory.IMPIEGATO


@pytest.mark.parametrize(
    ("level", "kind", "hourly"),
    [
        ("FUNZIONARIO", OvertimeKind.WEEKDAY, "19.04"),
        ("FUNZIONARIO", OvertimeKind.NIGHT_HOLIDAY, "24.83"),
        ("COLLABORATORE", OvertimeKind.NIGHT, "19.02"),
        ("OPERATORE", OvertimeKind.HOLIDAY, "17.41"),
    ],
    ids=[
        "functionary-day",
        "functionary-holiday-night",
        "collaborator-night",
        "driver-holiday",
    ],
)
def test_areas_and_driver_overtime(level: str, kind: OvertimeKind, hourly: str) -> None:
    """2025-2027 art. 11 p. 8, table B4 p. 21: two hours at the stated rate.

    2006-2009 art. 25(3)(f) p. 21: the driver's recorded excess hours
    are overtime, with the same area rate as other authorized overtime.
    """
    event = OvertimeEvent(date(2026, 3, 10), Decimal(2), kind=kind)
    roles = frozenset({"driver"}) if level == "OPERATORE" else frozenset()
    result = march_run(_ID, level, _CATEGORY, event, roles=roles)
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0")
    ] == [Decimal(hourly) * 2]


def test_position_award_paid_on_thirteen_monthly_instalments() -> None:
    """2019-2021 art. 87(2-4) p. 103: local EUR 3,900 per 13 months.

    Two thirds unconditional: 3,900 * 2/3 / 13 = EUR 200 monthly;
    the positive-results third, when locally awarded, is EUR 1,300.
    """
    plain = march_run(_ID, "FUNZIONARIO", _CATEGORY)
    assigned = march_run(
        _ID,
        "FUNZIONARIO",
        _CATEGORY,
        BonusEvent(date(2026, 3, 10), Decimal("1300.00")),
        elements=(IndividualElement("position_assignment", Decimal("200.00")),),
    )
    # Compare the 200 + 1,300 award before the statutory gross reduction.
    assert gross_before_public_tfr(assigned) - gross_before_public_tfr(
        plain
    ) == Decimal("1500.00")


@pytest.mark.parametrize(
    ("multiplier", "amount"),
    [("1.15", "43.79"), ("1.25", "47.60")],
    ids=["within-monthly-limit", "above-monthly-limit"],
)
def test_authorized_part_time_supplement_when_threshold_is_stated(
    multiplier: str, amount: str
) -> None:
    """2019-2021 art. 109(5-6) p. 131, 2025-2027 B4 p. 21.

    Two supplementary daytime hours of a funzionario: EUR 19.04 per
    overtime hour, multiplied by 1.15 = 43.792, or 1.25 = 47.60.
    The caller states whether the month's 25% part-time threshold was crossed.
    """
    result = march_run(
        _ID,
        "FUNZIONARIO",
        _CATEGORY,
        OvertimeEvent(
            date(2026, 3, 10),
            Decimal(2),
            kind=OvertimeKind.SUPPLEMENTARY,
            hourly_rate=Decimal("19.04"),
            multiplier=Decimal(multiplier),
        ),
    )
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0")
    ] == [Decimal(amount)]
