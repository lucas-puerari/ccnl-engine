"""Closing payroll in probation, joint AIOP-ARIS CCNL Art. 14, p. 17."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


def test_a_probation_end_pays_wages_and_accruals_without_notice() -> None:
    """March A1: wage 1,506.44, 34/12 x 57.94 ferie, 1,506.44/12 extra month.

    This is 164.16 of unused ferie and 125.54 of thirteenth; only the
    thirteenth joins the March wage in the TFR base under Art. 73 p. 99.
    """
    result = commercio_run(
        ccnl_id="sanita-privata-aiop-aris",
        level_code="A1",
        full_time_week_days=6,
        employment_period=EmploymentPeriod(
            date(2026, 3, 1),
            date(2026, 3, 31),
            probation_until=date(2026, 5, 31),
            ended_by=TerminationCause.DISMISSAL,
            just_cause=False,
        ),
    )
    assert amounts(result, "base_salary") == [Decimal("1506.44")]
    assert amounts(result, "leave_ferie") == [Decimal("164.16")]
    assert amounts(result, "extra_month_thirteenth") == [Decimal("125.54")]
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    assert decision.inputs["base"] == Decimal("1631.98")
    assert not any(d.reason_code == "notice_indemnity_due" for d in result.decisions)
