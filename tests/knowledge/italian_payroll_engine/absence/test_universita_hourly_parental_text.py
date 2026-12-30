"""University parental leave by the hour, 2024 art. 102(2), PDF p. 122.

Six hours make one leave day. For the 2026 collaborator, the monthly
EUR 2,132.25 over 30 days is EUR 71.08. The first 30 days retain the
whole daily pay. Later hours retain their statutory share without the
extra thirteenth-rateo reserved for overtime by 2008 art. 86(3), p. 65.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveTaken
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import HourlyParentalLeaveEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-aran")


def test_six_hours_use_daily_quota_for_full_and_partial_parental_leave() -> None:
    """2024 art. 102(1-2) p. 120: six hours equal one day, paid whole at first.

    Paid gross: 2,132.25 - 71.08 + integration - 42.65. The reduction uses
    2,132.25 x .80 x .025, not the cash after the paid share of the absence.
    """
    ccnl = load_ccnl("universita-aran")
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.parental_hourly is not None
    assert ccnl.work_rules.parental_hourly.daily_quota_hours
    for used, integration in ((0, Decimal("71.08")), (30, Decimal("56.86"))):
        event = HourlyParentalLeaveEvent(
            (LeaveHours(date(2026, 3, 2), Decimal(6)),),
            date(2025, 6, 1),
            ParentalLeaveTaken(used, 0, 0),
            Decimal(6),
            topped_up_days_before=Decimal(used),
            local_hourly_agreement=False,
        )
        result = commercio_run(
            event,
            ccnl_id="universita-aran",
            level_code="COLLABORATORE",
            category=WorkerCategory.IMPIEGATO,
        )
        deducted = [i.amount for i in result.pay_items if i.kind == "absence_deduction"]
        assert deducted == [Decimal("71.08")]
        assert [
            i.amount for i in result.pay_items if i.kind == "absence_integration_item"
        ] == [integration]
        assert result.period_gross - result.unpaid_absence_deduction == (
            Decimal("2132.25") - Decimal("71.08") + integration - Decimal("42.65")
        )
