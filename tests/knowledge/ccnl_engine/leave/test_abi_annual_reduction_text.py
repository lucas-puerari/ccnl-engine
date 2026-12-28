"""Signed ABI art. 108(7), coordinated PDF p. 256: annual paid day."""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.leave.types import LeaveBucket
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


def test_annual_paid_day_is_credited_as_hours() -> None:
    """Art. 108(7): one 7.4-hour paid day is credited in the calendar year.

    The common day of 7.4 hours is specified in art. 114(15), p. 271.
    """
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
    )
    found = {b.bucket: b for b in result.closing_state.accrual.leave.balances}
    assert found[LeaveBucket.ROL].accrued_twelfths == Decimal("7.4")
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.leave_rules is not None
    assert work.leave_rules.permits[0].annual_hours[0].hours == Decimal("7.4")
