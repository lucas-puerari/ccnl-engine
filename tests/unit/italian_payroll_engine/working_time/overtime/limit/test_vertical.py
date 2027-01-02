"""Direct tests of the annual and scheduled-day limits for vertical overtime."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.overtime.limit.rules import (
    _vertical_notices,
    limit_notices,
)

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.overtime.limit.models import AnnualLimits

_CCNL = "sanita-privata-aiop-aris"
_DAY = date(2026, 3, 10)


def _limits(ccnl: str) -> AnnualLimits:
    work = load_ccnl(ccnl).work_rules
    assert work is not None
    assert work.time_supplements is not None
    limits = work.time_supplements.annual_limits
    assert limits is not None
    return limits


def _hours(before: int) -> OvertimeEvent:
    return OvertimeEvent(
        _DAY,
        Decimal(10),
        kind=OvertimeKind.WEEKDAY,
        annual_overtime_hours_before=Decimal(before),
    )


def test_without_scheduled_days_the_vertical_cap_does_not_apply() -> None:
    """Art. 22 caps a vertical part time at 50 hours, not a full-time worker."""
    assert limit_notices(_hours(60), _limits(_CCNL)) == ()


def test_the_vertical_cap_drops_the_consent_hours_and_cites_its_own_clause() -> None:
    """Ten hours are free of the 150 consent hours of the general limit."""
    vertical = _limits(_CCNL).vertical_overtime
    assert vertical is not None
    general = _limits("edilizia-ance")
    limits = general.model_copy(update={"vertical_overtime": vertical})
    scheduled = frozenset({_DAY.weekday()})
    assert limit_notices(_hours(0), limits, vertical_workdays=scheduled) == ()
    (notice,) = limit_notices(_hours(0), limits, vertical_workdays=frozenset())
    assert notice.code == "vertical_overtime_outside_schedule"
    assert notice.message == (
        "vertical part-time overtime outside a scheduled workday; paid as worked"
    )
    assert notice.source == vertical.provenance.location
    assert (notice.capability, notice.blocks) == ("overtime", False)


def test_only_overtime_proper_consumes_the_new_limit() -> None:
    """Supplementary hours have their own rules; overtime uses 50 and weekday."""
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.time_supplements is not None
    limits = work.time_supplements.annual_limits
    assert limits is not None
    day = OvertimeEvent(
        _DAY,
        Decimal(2),
        kind=OvertimeKind.WEEKDAY,
        annual_overtime_hours_before=Decimal(49),
    )
    assert not _vertical_notices(
        day, limits.model_copy(update={"vertical_overtime": None}), frozenset({1})
    )
    assert not _vertical_notices(
        replace(day, kind=OvertimeKind.SUPPLEMENTARY), limits, frozenset({1})
    )
    assert {i.code for i in _vertical_notices(day, limits, frozenset({1}))} == {
        "overtime_annual_limit_passed"
    }
    assert {i.code for i in _vertical_notices(day, limits, frozenset({2}))} == {
        "overtime_annual_limit_passed",
        "vertical_overtime_outside_schedule",
    }


@pytest.mark.parametrize(
    ("before", "codes"),
    [
        (49, ()),
        (50, ("overtime_annual_limit_passed",)),
    ],
)
def test_the_fiftieth_hour_is_allowed_but_the_next_is_reported(
    before: int, codes: tuple[str, ...]
) -> None:
    """The scheduled day uses the 50-hour cap, not the general annual maximum."""
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.time_supplements is not None
    limits = work.time_supplements.annual_limits
    assert limits is not None
    event = OvertimeEvent(
        _DAY,
        Decimal(1),
        kind=OvertimeKind.WEEKDAY,
        annual_overtime_hours_before=Decimal(before),
    )
    issues = limit_notices(event, limits, vertical_workdays=frozenset({_DAY.weekday()}))
    assert tuple(issue.code for issue in issues) == codes
