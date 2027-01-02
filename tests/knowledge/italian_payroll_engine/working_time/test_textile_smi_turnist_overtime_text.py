"""SMI art. 36, signed 2022 PDF p. 56.

For a continuous half-hour extension of a squad shift, the special
rates are 40%, 61%, 67% and 72%, on EUR 1,853.17 / 173 per hour.
A half hour therefore pays EUR 7.50, 8.62, 8.94 or 9.21.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("kind", "expected"),
    [
        (OvertimeKind.WEEKDAY, "7.50"),
        (OvertimeKind.NIGHT, "8.62"),
        (OvertimeKind.HOLIDAY, "8.94"),
        (OvertimeKind.NIGHT_HOLIDAY, "9.21"),
    ],
    ids=["day-40", "night-61", "holiday-67", "night-holiday-72"],
)
def test_a_continuous_half_hour_after_a_shift(
    kind: OvertimeKind, expected: str
) -> None:
    """The caller certifies both rotating duty and continuous extension."""
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        roles=frozenset({"turnist_continuous_half_hour"}),
        seniority=new_hire(2026),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(
        employment=worker,
        year=2026,
        month=3,
        events=(OvertimeEvent(date(2026, 3, 10), Decimal("0.5"), kind=kind),),
    )
    assert sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal(expected)


def test_a_worker_without_the_continuous_extension_keeps_the_ordinary_rate() -> None:
    """Ordinary daytime half-hour: 0.5 x 1853.17 / 173 x 1.35."""
    result = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=3,
        events=(OvertimeEvent(date(2026, 3, 10), Decimal("0.5")),),
    )
    assert sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal("7.23")


def test_the_weekday_overtime_past_the_fifth_weekly_hour() -> None:
    """Art. 36: 35% on the first five weekly hours, 45% past them.

    Six hours after 40: 1,853.17 / 173 x (5 x 1.35 + 1.45) = 87.84.
    """
    result = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=3,
        events=(
            OvertimeEvent(
                date(2026, 3, 10), Decimal(6), weekly_hours_before=Decimal(40)
            ),
        ),
    )
    assert sum(
        (item.amount for item in result.pay_items if "_evt0" in item.item_id),
        Decimal(0),
    ) == Decimal("87.84")
