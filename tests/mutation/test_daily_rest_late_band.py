"""The late-rest indemnity is premium only and belongs to GPG alone."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import resolve_overtime_rate


def test_ordinary_overtime_does_not_take_late_rest_rate() -> None:
    """The two event kinds select 30% plus the hour or 40% alone."""
    bands = CCNLOvertimeBands.of(load_ccnl("vigilanza-privata-assiv"), 2026, "4")
    day = date(2026, 4, 8)
    late = OvertimeEvent(day, Decimal(2), kind=OvertimeKind.DAILY_REST_LATE_RECOVERY)
    ordinary = OvertimeEvent(day, Decimal(2))
    assert resolve_overtime_rate(late, bands).multiplier == Decimal("0.40")
    assert resolve_overtime_rate(ordinary, bands).multiplier == Decimal("1.30")


def test_the_indemnity_is_not_in_other_contracts() -> None:
    """A different agreement cannot use GPG art. 72 as its own rule."""
    bands = CCNLOvertimeBands.of(load_ccnl("autoscuole-unasca"), 2026, "4")
    late = OvertimeEvent(
        date(2026, 4, 8), Decimal(2), kind=OvertimeKind.DAILY_REST_LATE_RECOVERY
    )
    with pytest.raises(MissingRuleError, match="no first-tier percentage"):
        resolve_overtime_rate(late, bands)
