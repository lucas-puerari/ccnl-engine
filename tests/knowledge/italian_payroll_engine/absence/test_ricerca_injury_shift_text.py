"""Research staff: art. 18(1), 2002 agreement p. 68 (2017 compilation).

Art. 48(5), pp. 34-35; retained by the signed 2019-2021 agreement,
art. 124(3), p. 148, and art. 136, p. 160 respectively.

Level VI monthly salary in March 2026: EUR 2,170.13. The full-time
35-hour shift worker receives the same EUR 2,170.13; a 28-hour worker
under that schedule receives 28/35 of it, EUR 1,736.10. An injury of
2-6 March receives the whole fixed wage, without double counting insurance.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("enti-ricerca-aran")


def _run(
    *events: WorkInjuryEvent,
    weekly_hours: WeeklyHours | None = None,
    full_time_weekly_hours: WeeklyHours | None = None,
) -> PeriodResult:
    return commercio_run(
        *events,
        ccnl_id="enti-ricerca-aran",
        level_code="VI",
        category=WorkerCategory.IMPIEGATO,
        weekly_hours=weekly_hours,
        full_time_weekly_hours=full_time_weekly_hours,
    )


def test_locally_approved_35_hour_shift_is_full_time() -> None:
    """Art. 48(5), pp. 34-35: the body adopts 35 weekly hours in shifts."""
    full = WeeklyHours(Decimal(35))
    assert _run(weekly_hours=full, full_time_weekly_hours=full).period_gross == Decimal(
        "2170.13"
    )
    assert _run(
        weekly_hours=WeeklyHours(Decimal(28)), full_time_weekly_hours=full
    ).period_gross == Decimal("1736.10")  # 2170.13 x 28 / 35


def test_injury_keeps_full_fixed_monthly_pay() -> None:
    """Art. 18(1), p. 68: whole art. 17(9)(a) pay until recovery."""
    worked = _run()
    injured = _run(WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 6)))
    assert worked.period_gross == Decimal("2170.13")
    deduction = sum(
        (i.amount for i in injured.pay_items if i.kind == "absence_deduction"),
        Decimal(0),
    )
    replacement = sum(
        (i.amount for i in injured.pay_items if i.kind == "absence_integration_item"),
        Decimal(0),
    )
    # Four absent days, 4 x 2170.13 / 30 = 289.35 after rounding.
    # The deduction and replacement cancel; the base salary is not added twice.
    assert deduction == replacement == Decimal("289.35")
    assert injured.period_gross - deduction == worked.period_gross
