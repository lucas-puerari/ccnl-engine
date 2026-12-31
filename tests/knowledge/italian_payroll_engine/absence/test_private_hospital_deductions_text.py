"""Joint AIOP-ARIS CCNL of 8 October 2020, Art. 34(7), 41 and 58.

PDF p. 49, 'per il numero di ore non recuperate'; p. 54, 'corrispondente
al ritardo stesso'; p. 88, 'sulla base di 1/26'. The caller states the
hours actually deductible, not excused delays or recovered permission.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")
_CCNL = "sanita-privata-aiop-aris"
_DAY = date(2026, 3, 10)


def _deduction(*events: AbsenceEvent, level: str = "A1") -> Decimal:
    """Calculate a regular March payroll with the stated unpaid events.

    Returns:
        The sum of the absence deductions in that run.
    """
    result = commercio_run(*events, ccnl_id=_CCNL, level_code=level)
    return sum(
        (item.amount for item in result.pay_items if item.kind == "absence_deduction"),
        Decimal(0),
    )


def test_ordinary_lateness_loses_only_the_hours_missed() -> None:
    """One ordinary hour loses 1,506.44 / 26 / 6 = 9.66; excused loses zero."""
    event = AbsenceEvent(_DAY, Decimal(1), no_pay_due=False, suspends_accrual=False)
    assert _deduction(event) == Decimal("9.66")
    assert _deduction() == Decimal(0)


@pytest.mark.parametrize(
    ("working_days", "hours", "lost"),
    [(1, 6, "57.94"), (None, 2, "19.31")],
    ids=["full-day", "two-hours"],
)
def test_unpaid_absence_uses_the_daily_or_hourly_quota(
    working_days: int | None, hours: int, lost: str
) -> None:
    """One day is 1,506.44 / 26; two hours is 1,506.44 / 26 / 6 x 2."""
    event = AbsenceEvent(
        _DAY,
        Decimal(hours),
        working_days=working_days,
        no_pay_due=working_days is not None,
        suspends_accrual=False,
    )
    assert _deduction(event) == Decimal(lost)


def test_unpaid_absence_uses_the_38_hour_divisor() -> None:
    """D4: two hours lose 2,209.98 x 2 / (26 x 6.33) = 26.86."""
    event = AbsenceEvent(_DAY, Decimal(2), no_pay_due=False, suspends_accrual=False)
    assert _deduction(event, level="D4") == Decimal("26.86")


def test_only_unrecovered_permission_hours_are_deducted() -> None:
    """February permission: three hours out, two recovered, one loses 9.66."""
    unrecovered = AbsenceEvent(
        _DAY, Decimal(3 - 2), no_pay_due=False, suspends_accrual=False
    )
    assert _deduction(unrecovered) == Decimal("9.66")
    assert _deduction() == Decimal(0)
