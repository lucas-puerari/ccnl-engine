"""The notice of a Sunday night sent as an ordinary night."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import Any, cast

import pytest

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    NightShiftEvent,
    ShiftWorkEvent,
)
from italian_payroll_engine.working_time.supplement.sunday.rules import (
    SUNDAY_NIGHT_AS_ORDINARY,
    sunday_night_issue,
)

_SUNDAY = date(2026, 9, 6)
_HOURS = Decimal(8)


def _band(*, apart: bool = True) -> Any:  # noqa: ANN401
    return cast("Any", SimpleNamespace(code="NIGHT", sunday_apart=apart))


@pytest.mark.parametrize(
    ("event", "capability", "with_rest", "without"),
    [
        (
            NightShiftEvent(_SUNDAY, hours=_HOURS),
            "night_work",
            "night_holiday_compensatory_rest",
            "night_holiday",
        ),
        (
            ShiftWorkEvent(_SUNDAY, hours=_HOURS),
            "shift_work",
            "night_holiday_shift_compensatory_rest",
            "night_holiday_shift",
        ),
    ],
)
def test_the_notice_names_the_kinds(
    event: NightShiftEvent | ShiftWorkEvent,
    capability: str,
    with_rest: str,
    without: str,
) -> None:
    """The kind with the rest on another day first, then the one without."""
    assert sunday_night_issue(event, _band()) == CalculationIssue(
        SUNDAY_NIGHT_AS_ORDINARY,
        "2026-09-06 is a Sunday, a festive day of the CCNL, and "
        f"{type(event).__name__} pays its night hours as an ordinary night "
        f"(band NIGHT): send HolidayWorkEvent with kind {with_rest} when the "
        f"weekly rest falls on another day, {without} when it does not",
        CalculationStatus.PROVISIONAL,
        capability=capability,
        cause=IssueCause.CONDITION,
    )


@pytest.mark.parametrize(
    ("event", "apart"),
    [
        pytest.param(NightShiftEvent(_SUNDAY, hours=_HOURS), False, id="no-own-row"),
        pytest.param(
            NightShiftEvent(date(2026, 9, 7), hours=_HOURS), True, id="monday"
        ),
        pytest.param(
            NightShiftEvent(date(2026, 9, 5), hours=_HOURS), True, id="saturday"
        ),
        pytest.param(HolidayWorkEvent(_SUNDAY, hours=_HOURS), True, id="holiday-work"),
    ],
)
def test_no_notice(event: NightShiftEvent | HolidayWorkEvent, apart: bool) -> None:
    """Another day, holiday work, or a CCNL without a row of its own."""
    assert sunday_night_issue(event, _band(apart=apart)) is None
