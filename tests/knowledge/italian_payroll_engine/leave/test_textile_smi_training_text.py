"""SMI art. 65, signed 2022 PDF pp. 80-81: continuing training permits.

The individual limit is 150 paid hours a calendar year, not the six hours
per worker used to compute the shared company pool. The employer authorises
hours within that separate pool. Level 3 March 2026 keeps EUR 1,853.17
when the last permitted hour is taken; an unpaid hour would cost EUR 10.53
(1,853.17 / 176 March working hours).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    StudyPermitEvent,
    StudyPermitKind,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _training(previous: int) -> Decimal:
    result = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=3,
        events=(
            StudyPermitEvent(
                date(2026, 3, 10),
                StudyPermitKind.RIGHT_TO_STUDY,
                Decimal(1),
                Decimal(previous),
            ),
        ),
    )
    return result.period_gross


def test_training_last_hour_is_paid_but_the_next_is_refused() -> None:
    """The signed 150-hour individual limit includes the 150th hour."""
    assert _training(149) == Decimal("1853.17")
    with pytest.raises(InvalidInputError, match="150 the CCNL pays"):
        _training(150)


def test_an_hour_without_a_training_permit_is_unpaid() -> None:
    """The paid permit avoids the ordinary deduction of EUR 10.53."""
    result = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=3,
        events=(AbsenceEvent(date(2026, 3, 10), Decimal(1), no_pay_due=True),),
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "absence_deduction"
    ] == [Decimal("10.53")]
