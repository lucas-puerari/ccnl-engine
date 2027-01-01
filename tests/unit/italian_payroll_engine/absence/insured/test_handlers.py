"""Maternity and injury cannot replace unsourced ordinary pay."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.handlers import (
    _handle_maternity_leave,
    _handle_work_injury,
)
from italian_payroll_engine.events import MaternityLeaveEvent, WorkInjuryEvent
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx


@pytest.mark.parametrize("capability", ["maternity_leave", "workplace_injury"])
def test_no_daily_quota_blocks_the_insured_days(capability: str) -> None:
    """Without a CCNL quota both handlers block and leave earnings unchanged."""
    ctx: _EventHandlerCtx = event_context(_req(3), daily_quota=False)
    day = date(2026, 3, 10)
    effect: EventEffect = (
        _handle_maternity_leave(MaternityLeaveEvent(day, day), ctx)
        if capability == "maternity_leave"
        else _handle_work_injury(WorkInjuryEvent(day, day), ctx)
    )
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (
        "insured_absence_without_daily_quota",
        capability,
        True,
    )
