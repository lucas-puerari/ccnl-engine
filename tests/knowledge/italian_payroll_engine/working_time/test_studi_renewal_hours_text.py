"""Studi renewal, arts. 95 and 95 bis, p. 12, effective 4 December 2026.

Level 3 in December has the 1,726.37 minimum and two 22.00 scatti:
1,770.37 per month, or 1,770.37/170 per hour. Two overtime hours are
2 * 1,770.37/170 * 1.15 = 23.95 before, and at 1.20 = 24.99 after.
Eight ordinary night or Sunday hours have 8 * 1,770.37/170 * .30 =
24.99 premium; night on Sunday gets one premium, not two. The 50%
omitted night/holiday overtime band still gives 31.24 for two hours.
Art. 95 on p. 12 says "nei giorni festivi e nelle domeniche": Sunday
6 December has 1,770.37/170 * 1.30 = EUR 13.54 for one overtime
hour; the old weekly-rest premium was 30% under STUDI_RIPOSO.
At night on Sunday the festive night's 50% applies, 1,770.37/170 * 1.50 =
15.62, one premium: Sundays stand beside the holidays in the new art. 95.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.working_time.event_kinds import HolidayWorkKind
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")


def _run(event: WorkEvent) -> Decimal:
    result = commercio_run(
        event,
        month=12,
        ccnl_id="studi-professionali-confprofessioni",
        level_code="3",
    )
    return amounts(result, "2026-12-regular_evt0")[0]


def test_weekday_overtime_on_either_side_of_signature() -> None:
    """The dated 15% to 20% increment for hours actually worked."""
    assert _run(
        OvertimeEvent(date(2026, 12, 3), Decimal(2), kind=OvertimeKind.WEEKDAY)
    ) == Decimal("23.95")
    assert _run(
        OvertimeEvent(date(2026, 12, 4), Decimal(2), kind=OvertimeKind.WEEKDAY)
    ) == Decimal("24.99")
    assert _run(
        OvertimeEvent(date(2026, 12, 4), Decimal(2), kind=OvertimeKind.NIGHT_HOLIDAY)
    ) == Decimal("31.24")


def test_sunday_overtime_by_day_and_at_night() -> None:
    """At 30% the hour is 13.54; at the 50% of a festive night it is 15.62."""
    for kind, paid in (
        (OvertimeKind.SUNDAY, "13.54"),
        (OvertimeKind.NIGHT_SUNDAY, "15.62"),
    ):
        event = OvertimeEvent(date(2026, 12, 6), Decimal(1), kind=kind)
        assert _run(event) == Decimal(paid)


def test_ordinary_night_and_sunday_start_at_signature() -> None:
    """No automatic ordinary-night band existed the day before renewal."""
    with pytest.raises(MissingRuleError):
        _run(NightShiftEvent(date(2026, 12, 3), hours=Decimal(8)))
    assert _run(NightShiftEvent(date(2026, 12, 4), hours=Decimal(8))) == Decimal(
        "24.99"
    )
    assert _run(
        HolidayWorkEvent(
            date(2026, 12, 6), hours=Decimal(8), kind=HolidayWorkKind.SUNDAY
        )
    ) == Decimal("24.99")
    assert _run(
        HolidayWorkEvent(
            date(2026, 12, 6), hours=Decimal(8), kind=HolidayWorkKind.NIGHT_SUNDAY
        )
    ) == Decimal("24.99")
