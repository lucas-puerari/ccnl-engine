"""Technologist family leave: sequence Art. 2 p. 4, 2024 Arts. 17, 97, 99, 102.

Sequence tabular EUR 2,878.15 in March 2026; no area allowances apply.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    HourlyParentalLeaveEvent,
    InsuredPermitKind,
    LeaveHours,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from tests.knowledge.italian_payroll_engine.absence import (
    test_tecnologi_paid_leaves_text as paid,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("universita-tecnologi-aran")
_BORN = date(2025, 6, 1)
_WEEK = tuple(date(2026, 3, n) for n in range(2, 7))


def _unchanged(event: WorkEvent) -> None:
    worked, leave = paid._run(), paid._run(event)
    assert gross_before_public_tfr(worked) == Decimal("2878.15")
    assert gross_before_public_tfr(
        leave
    ) - leave.unpaid_absence_deduction == gross_before_public_tfr(worked)


def test_marriage() -> None:
    """2024 Art. 97(2,4), pp. 116-117: 15 consecutive paid days."""
    _unchanged(
        DisabilityPermitEvent(
            tuple(date(2026, 3, 7) + timedelta(days=n) for n in range(15)),
            kind=InsuredPermitKind.MARRIAGE,
        )
    )


def test_parental() -> None:
    """2024 Art. 102(1), pp. 121-122: five days within thirty are paid whole.

    Five days after thirty lose 20% * (2878.15 / 30 * 5) = EUR 95.94.
    """

    def leave(previous: int) -> ParentalLeaveEvent:
        return ParentalLeaveEvent(
            _WEEK[0],
            _WEEK[-1],
            _BORN,
            ParentalLeaveTaken(previous, previous, 0),
            protection_ended_on=date(2025, 9, 1),
            topped_up_days_before=previous,
        )

    _unchanged(leave(25))
    reduced = paid._run(leave(30))
    assert gross_before_public_tfr(
        reduced
    ) - reduced.unpaid_absence_deduction == Decimal("2782.21")


def test_hourly_parental() -> None:
    """2024 Art. 102(2), p. 122: two blocks of three hours equal one paid day."""
    _unchanged(
        HourlyParentalLeaveEvent(
            (LeaveHours(_WEEK[0], Decimal(3)), LeaveHours(_WEEK[1], Decimal(3))),
            _BORN,
            ParentalLeaveTaken(25, 25, 0),
            Decimal(6),
            protection_ended_on=date(2025, 9, 1),
            topped_up_days_before=Decimal(25),
            local_hourly_agreement=False,
        )
    )


def test_law_104() -> None:
    """2024 Art. 99(1), p. 118: three days or eighteen hours per month."""
    _unchanged(DisabilityPermitEvent(_WEEK[:3]))
    _unchanged(DisabilityPermitEvent((), hours=(LeaveHours(_WEEK[0], Decimal(3)),)))


def test_violence() -> None:
    """2024 Art. 17(1,3), p. 28: 120 days, paid like maternity."""
    _unchanged(GenderViolenceLeaveEvent(days=_WEEK, days_taken_before=Decimal(115)))
