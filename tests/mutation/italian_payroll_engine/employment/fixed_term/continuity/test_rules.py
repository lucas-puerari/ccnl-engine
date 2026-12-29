"""The days of work asked of a fixed-term worker, told from the hire."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.fixed_term.continuity.rules import (
    short_service_notice,
)

_HIRED = date(2026, 2, 3)


@pytest.mark.parametrize(
    ("from_day", "after", "assumed"),
    [(31, 30, True), (31, 34, True), (31, 35, False), (7, 6, True), (7, 7, False)],
)
def test_the_days_a_week_of_six_can_hold(
    from_day: int, after: int, *, assumed: bool
) -> None:
    """Thirty days worked take five weeks."""
    first = _HIRED + timedelta(days=after)
    found = short_service_notice(_HIRED, first, from_day, "sickness")
    assert bool(found) is assumed


def test_the_notice_does_not_block() -> None:
    """It says what the run counts."""
    first = _HIRED + timedelta(days=30)
    (notice,) = short_service_notice(_HIRED, first, 31, "sickness")
    assert notice.code == "continuous_work_assumed"
    assert notice.message == (
        "the CCNL asks 30 days of work in a row before this treatment: the run counts "
        "the days from the hire (2026-02-03), which hold fewer days worked, and does "
        "not know of a break between them"
    )
    assert notice.status is CalculationStatus.PROVISIONAL
    assert notice.capability == "sickness"
    assert notice.cause is IssueCause.CONDITION
    assert notice.blocks is False
