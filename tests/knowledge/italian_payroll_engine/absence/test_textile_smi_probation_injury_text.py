"""Renewal art. 30, p. 11: the injury is paid during probation.

The 2026 level 3 earns EUR 1,853.17 a month; the first three injury
waiting days are EUR 1,853.17 / 26 * 3 = EUR 213.83. Unlike an
ordinary illness in the probation, the company owes its full injury top-up.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("tessile-smi")


def test_first_injury_days_are_paid_during_probation() -> None:
    """The signed renewal expressly preserves employer integration in probation."""
    result = commercio_run(
        WorkInjuryEvent(date(2026, 3, 4), date(2026, 3, 13)),
        ccnl_id="tessile-smi",
        level_code="3",
        month=3,
        employment_period=EmploymentPeriod(
            date(2026, 2, 1), probation_until=date(2026, 4, 30)
        ),
    )
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_crnz")
    ] == [Decimal("213.83")]
    assert any(
        item.amount > 0 for item in result.pay_items if item.item_id.endswith("_intg")
    )
