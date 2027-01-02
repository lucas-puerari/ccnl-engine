"""Funzioni Centrali: supplementary hours, the hour bank and mission costs."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, TravelAllowanceEvent
from italian_payroll_engine.inputs import LeaveBalance, WeeklyHours
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.working_time.types import OvertimeKind
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("funzioni-centrali-aran")
_CCNL = "funzioni-centrali-aran"
_DAY = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("hours", "roles", "amount"),
    [
        pytest.param("10", (), "146.51", id="within-a-quarter"),
        pytest.param("30", (), "452.91", id="past-a-quarter"),
        pytest.param(
            "10", ("administration_revenue_agency",), "169.95", id="with-allowance"
        ),
    ],
)
def test_supplementary_hours(hours: str, roles: tuple[str, ...], amount: str) -> None:
    """c246097 art. 29(2), (5)-(6), p. 41, for 18 hours of 36 a week.

    The hour is 917.28 x 13/12 / 78 = 12.74. Ten hours at 115% are 146.51.
    With 78 agreed hours the quarter is 19.5: 19.5 at 115% and 10.5 at 125%
    are 452.91. The Revenue Agency allowance, paid twelve times, adds
    317.95 / 2 / 78 to the hour: 14.7782 x 1.15 x 10 = 169.95.
    """
    result = commercio_run(
        OvertimeEvent(
            _DAY,
            Decimal(hours),
            kind=OvertimeKind.SUPPLEMENTARY,
            agreed_monthly_hours=Decimal(78),
            supplementary_hours_before=Decimal(0),
        ),
        ccnl_id=_CCNL,
        level_code="ASSISTENTI",
        roles=frozenset(roles),
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    (item,) = [i for i in result.pay_items if i.kind == "overtime_earning"]
    assert item.amount == Decimal(amount)


def test_banked_hours_pay_only_the_premium() -> None:
    """c84769 art. 27(2)-(3), p. 33: 12.74 x 15% x 10 = 19.11, ten hours kept."""
    result = commercio_run(
        OvertimeEvent(_DAY, Decimal(10), kind=OvertimeKind.WEEKDAY, banked=True),
        ccnl_id=_CCNL,
        level_code="ASSISTENTI",
    )
    (item,) = [i for i in result.pay_items if i.kind == "overtime_earning"]
    account = {b.bucket: b.accrued for b in result.leave_balances}
    assert item.amount == Decimal("19.11")
    assert account[LeaveBucket.BANCA_ORE] == 10


def test_banked_hours_left_are_paid_in_december() -> None:
    """Art. 27(2), p. 33: usable "entro l'anno successivo", our declared reading.

    Ten hours of 2025 left in December 2026 at 1834.56 / 156: 117.60. The ten
    hours of 2026 stay in the account.
    """
    left = tuple(
        LeaveBalance(LeaveBucket.BANCA_ORE, year, Decimal(10) * 12, Decimal(0))
        for year in (2025, 2026)
    )
    result = commercio_run(
        month=12,
        ccnl_id=_CCNL,
        level_code="ASSISTENTI",
        opening=fresh_tax_year(2026, leave_balances=left),
    )
    assert amounts(result, "leave_banca_ore") == [Decimal("117.60")]


@pytest.mark.parametrize(
    ("day", "hours", "receipts", "paid"),
    [
        pytest.param(date(2026, 8, 6), "8", "30", "22.26", id="one-meal-before"),
        pytest.param(date(2026, 8, 6), "13", "60", "44.26", id="two-meals-before"),
        pytest.param(date(2026, 8, 7), "12", "30", "24.48", id="one-meal"),
        pytest.param(date(2026, 8, 7), "13", "60", "48.68", id="two-meals"),
        pytest.param(date(2026, 8, 7), "13", "35", "35.00", id="actual-cost"),
    ],
)
def test_mission_meals_up_to_the_ceiling(
    day: date, hours: str, receipts: str, paid: str
) -> None:
    """c84769 art. 82(1), p. 94, then c246097 art. 39(1)(c)-(d), p. 56."""
    result = commercio_run(
        TravelAllowanceEvent(
            day,
            1,
            True,
            "one",
            mission_hours=Decimal(hours),
            eligible_meal_expenses=Decimal(receipts),
        ),
        month=8,
        ccnl_id=_CCNL,
        level_code="ASSISTENTI",
    )
    (item,) = [i for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert item.amount == Decimal(paid)


@pytest.mark.parametrize(
    ("day", "mission_day", "paid"),
    [
        pytest.param(date(2026, 8, 4), 1, "51.64", id="before"),
        pytest.param(date(2026, 8, 7), 1, "56.80", id="after"),
        pytest.param(date(2026, 8, 7), 240, "28.40", id="last-day-of-240"),
    ],
)
def test_operations_without_meals_or_lodging(
    day: date, mission_day: int, paid: str
) -> None:
    """Two days at 25.82 (c84769 p. 95), then 28.40 (c246097 p. 57).

    Art. 39(10), p. 58: nothing after the 240th day in the same place.
    """
    result = commercio_run(
        TravelAllowanceEvent(
            day, 2, True, "none", special_mission=True, mission_day=mission_day
        ),
        month=8,
        ccnl_id=_CCNL,
        level_code="ASSISTENTI",
    )
    (item,) = [i for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert item.amount == Decimal(paid)
