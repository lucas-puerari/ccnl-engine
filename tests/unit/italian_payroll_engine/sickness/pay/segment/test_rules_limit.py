"""A day past the paid days of a fixed-term contract pays nothing."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.pay.segment.rules import _segment_pay

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.term.rules import SicknessTerms


def test_no_share_no_top_up_and_no_waiting_pay() -> None:
    """D.L. 463/1983 art. 5."""
    day = date(2026, 3, 9)
    segment = SickDaySegment(
        day, day, 4, SickDayKind.FIXED_TERM_LIMIT, Decimal("0.5"), Decimal(1)
    )
    unread = cast("tuple[SickPayRules, SicknessTerms]", None)

    paid = _segment_pay(segment, Decimal(100), unread, excluded=False)

    assert paid == (Decimal(0), Decimal(0), Decimal(0))
