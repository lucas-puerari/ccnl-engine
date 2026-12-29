"""Signed ABI art. 108(7), coordinated PDF p. 256: annual paid day."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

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


def test_a_half_hour_annual_reduction_is_refused() -> None:
    """Art. 108(7): a request below one hour cannot spend EUR 6.69 at 3A1."""
    with pytest.raises(InvalidInputError, match="needs 1 hours"):
        commercio_run(
            LeaveTakenEvent(date(2026, 3, 10), LeaveBucket.ROL, Decimal("0.5")),
            ccnl_id="bancari-abi",
            level_code="3A1",
        )


def test_one_hour_annual_reduction_keeps_full_monthly_pay() -> None:
    """Art. 108(7): a permitted hour leaves 2742.34 in the month."""
    result = commercio_run(
        LeaveTakenEvent(date(2026, 3, 10), LeaveBucket.ROL, Decimal(1)),
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=EmploymentPeriod(date(2026, 3, 1)),
    )
    assert result.period_gross == Decimal("2742.34")
