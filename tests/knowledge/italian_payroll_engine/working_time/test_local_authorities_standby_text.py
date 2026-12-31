"""Local standby under the 2016-2018 Art. 24, PDF pp. 33-34."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import StandbyEvent, StandbyKind
from italian_payroll_engine.inputs import PublicEndOfService
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("funzioni-locali-aran")
_D = Decimal


def _run(*events: StandbyEvent) -> PeriodResult:
    """Set up the March 2026 Istruttore and public end-of-service regime.

    Returns:
        The result of the payroll with the selected standby turns.
    """
    return commercio_run(
        *events,
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        public_end_of_service=PublicEndOfService.TFR_INPS,
    )


def test_ordinary_and_weekly_rest_turns_with_short_turn_premium() -> None:
    """12h x 10.33/12 = 10.33; 6h x 20.66/12 x 1.10 = 11.36."""
    ordinary = StandbyEvent(date(2026, 3, 10), StandbyKind.HOURS, _D(12))
    weekly_rest = StandbyEvent(date(2026, 3, 15), StandbyKind.HOLIDAY_HOURS, _D(6))
    result = _run(ordinary, weekly_rest)
    base = _run()
    assert [i.amount for i in result.pay_items if i.kind == "standby_earning"] == [
        _D("10.33"),
        _D("11.36"),
    ]
    assert result.paid_gross - base.paid_gross == _D("21.69")
    before = {c.name: c.amount for c in base.contribution_breakdown.components}
    after = {c.name: c.amount for c in result.contribution_breakdown.components}
    assert after["tfr_employer"] == before["tfr_employer"]
    assert result.contribution_breakdown.employee > base.contribution_breakdown.employee
    assert (
        result.closing_state.cash.earnings.taxable
        > base.closing_state.cash.earnings.taxable
    )
