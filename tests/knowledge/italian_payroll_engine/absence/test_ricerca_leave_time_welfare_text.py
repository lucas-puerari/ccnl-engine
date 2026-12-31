"""Research leave, time and welfare in the signed 2024 agreement and 2002 clauses.

The 2025-2027 C3 table p. 27 sets level VI at EUR 2,170.13 monthly.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

import pytest

from italian_payroll_engine.events import AbsenceEvent, OvertimeEvent, WelfareEvent
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("enti-ricerca-aran")


def _run(*events: WorkEvent) -> PeriodResult:
    return commercio_run(
        *events,
        ccnl_id="enti-ricerca-aran",
        level_code="VI",
        category=WorkerCategory.IMPIEGATO,
        weekly_hours=WeeklyHours(Decimal(36)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )


@pytest.mark.parametrize("reason", ["phd_scholarship", "spouse_abroad", "other_work"])
def test_approved_unpaid_research_leave(reason: str) -> None:
    """2024 art. 133 p. 157 and 2002 art. 14 c. 2, 2017 collection p. 72.

    Entire March without salary: the full EUR 2,170.13 is deducted.
    """
    result = _run(
        AbsenceEvent(
            date(2026, 3, 1),
            Decimal(160),
            end_date=date(2026, 3, 31),
            no_pay_due=True,
            suspends_accrual=True,
            reason=reason,
        )
    )
    assert result.unpaid_absence_deduction == Decimal("2170.13")
    assert result.paid_gross == Decimal(0)


def test_new_probation_is_unpaid_at_the_originating_institution() -> None:
    """January 2024 Art. 124(10), physical p. 151: the old post is unpaid."""
    result = _run(
        AbsenceEvent(
            date(2026, 3, 1),
            Decimal(160),
            end_date=date(2026, 3, 31),
            no_pay_due=True,
            reason="new_public_probation",
        )
    )
    assert result.unpaid_absence_deduction == Decimal("2170.13")
    assert result.paid_gross == Decimal(0)


def test_unrecovered_short_leave_is_deducted() -> None:
    """2024 art. 135 c. 3 p. 159: unrecovered hours reduce salary.

    Six hours of the 36-hour weekly schedule cost 2,170.13 / 156 * 6
    = EUR 83.47, using the agreement's monthly hourly divisor.
    """
    result = _run(
        AbsenceEvent(
            date(2026, 3, 10),
            Decimal(6),
            hourly_rate=Decimal("2170.13") / Decimal(156),
            no_pay_due=False,
            suspends_accrual=False,
            reason="unrecovered_short_permit",
        )
    )
    assert result.unpaid_absence_deduction == Decimal("83.47")


def test_authorized_travel_counted_as_worked_hours() -> None:
    """2024 art. 136 p. 160 and 2002 art. 48 c. 1, 2017 collection p. 33.

    After 36 ordinary hours, two authorized hours of travel to and from
    the external work site are worked hours. At the stated EUR 15 hourly
    overtime rate and multiplier 1, they add EUR 30 to monthly gross.
    """
    result = _run(
        OvertimeEvent(
            date(2026, 3, 10),
            Decimal(2),
            hourly_rate=Decimal(15),
            multiplier=Decimal(1),
            weekly_hours_before=Decimal(36),
        )
    )
    assert result.period_gross == Decimal("2200.13")


def test_body_agreed_welfare_is_supplied_as_an_event() -> None:
    """2024 art. 144 cc. 1-2 p. 172: body bargaining sets the benefit.

    An approved EUR 40 benefit posts EUR 40 of welfare, not salary.
    """
    result = _run(WelfareEvent(date(2026, 3, 10), Decimal(40)))
    assert result.period_gross == Decimal("2170.13")
    assert [i.amount for i in result.pay_items if i.item_id.endswith("evt0")] == [
        Decimal("40.00")
    ]
