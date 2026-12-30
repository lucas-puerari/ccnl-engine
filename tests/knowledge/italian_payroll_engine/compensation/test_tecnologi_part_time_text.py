"""Part-time technologist fixed pay and independently stated performance."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import NotRequired, TypedDict

import pytest

from italian_payroll_engine.events import BonusEvent, MaternityLeaveEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

pytestmark = pytest.mark.census("universita-tecnologi-aran")
_ID = "universita-tecnologi-aran"


class _Options(TypedDict):
    ccnl_id: str
    level_code: str
    category: WorkerCategory
    employment_period: EmploymentPeriod
    weekly_hours: WeeklyHours
    full_time_weekly_hours: WeeklyHours
    work_pattern: NotRequired[WorkPattern]


def test_half_time_fixed_salary_uses_technologist_table() -> None:
    """2024 art. 109(10) p. 132, sequence table A p. 9, 2026 B2 p. 22.

    EUR 34,537.80 / 12 = 2,878.15; 18/36 hours pays 1,439.08.
    No university-area monthly allowances are added.
    """
    result = commercio_run(
        ccnl_id=_ID,
        level_code="TECNOLOGO",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert [i.amount for i in result.pay_items if i.kind == "base_salary_earning"] == [
        Decimal("1439.08")
    ]


def test_local_award_is_not_automatically_halved() -> None:
    """2024 art. 109(11) p. 132: stated EUR 120 remains EUR 120 at 18/36.

    Sequence art. 5 p. 6 funds performance with third-party receipts and
    statutory resources; the institution determines the actual award.
    """
    options: _Options = {
        "ccnl_id": _ID,
        "level_code": "TECNOLOGO",
        "category": WorkerCategory.IMPIEGATO,
        "employment_period": EmploymentPeriod(date(2026, 1, 1)),
        "weekly_hours": WeeklyHours(Decimal(18)),
        "full_time_weekly_hours": WeeklyHours(Decimal(36)),
    }
    plain = commercio_run(**options)
    awarded = commercio_run(BonusEvent(date(2026, 3, 10), Decimal(120)), **options)
    assert awarded.period_gross - plain.period_gross == Decimal(120)


def test_vertical_maternity_keeps_monthly_part_time_base() -> None:
    """2024 art. 109(9) pp. 131-132: full leave period despite off-days.

    On a three-day 24/36 week, 2,878.15 x 24/36 = EUR 1,918.77.
    A March-wide maternity period includes the two nonworking weekdays.
    """
    pattern = WorkPattern(
        weekday_hours=(
            Decimal(8),
            Decimal(8),
            Decimal(8),
            Decimal(0),
            Decimal(0),
            Decimal(0),
            Decimal(0),
        )
    )
    opts: _Options = {
        "ccnl_id": _ID,
        "level_code": "TECNOLOGO",
        "category": WorkerCategory.IMPIEGATO,
        "employment_period": EmploymentPeriod(date(2026, 1, 1)),
        "work_pattern": pattern,
        "weekly_hours": WeeklyHours(Decimal(24)),
        "full_time_weekly_hours": WeeklyHours(Decimal(36)),
    }
    regular = commercio_run(**opts)
    maternity = commercio_run(
        MaternityLeaveEvent(date(2026, 3, 1), date(2026, 3, 31)), **opts
    )
    assert gross_before_public_tfr(
        regular
    ) - regular.unpaid_absence_deduction == Decimal("1918.77")
    assert gross_before_public_tfr(
        maternity
    ) - maternity.unpaid_absence_deduction == Decimal("1918.77")
