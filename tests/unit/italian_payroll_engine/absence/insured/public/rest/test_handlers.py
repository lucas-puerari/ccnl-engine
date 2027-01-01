"""Public nursing rests are paid as work under D.Lgs. 151/2001 art. 39(2)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.public.rest.handlers import (
    handle_public_rest,
)
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.events import LeaveHours, NursingRestEvent
from italian_payroll_engine.pay_item.models import (
    AbsenceDeduction,
    AbsenceIntegrationItem,
)
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.public.builders import (
    BORN,
    WEEK,
    context,
    no_hourly_base,
    run_handler,
)

_RESTS = NursingRestEvent(
    (
        LeaveHours(date(2026, 2, 27), Decimal(1)),
        LeaveHours(WEEK[0], Decimal(2)),
        LeaveHours(date(2026, 4, 1), Decimal(1)),
    ),
    BORN,
)


@pytest.mark.parametrize("has_hourly_pay", [True, False])
def test_only_the_hours_in_the_month_are_replaced(*, has_hourly_pay: bool) -> None:
    """The two March hours are neutral even if the contract cannot price them."""
    effect = run_handler(
        handle_public_rest, _RESTS, ctx=None if has_hourly_pay else no_hourly_base()
    )
    (decision,) = effect.decisions
    assert decision.capability == "nursing_rests"
    assert (
        decision.inputs["first_day"]
        == decision.inputs["last_day"]
        == WEEK[0].isoformat()
    )
    assert decision.rule == "ccnl/sanita-aran:work_rules.insured_absence"
    assert (
        decision.source
        == present(context().insured).rates.nursing_rest.provenance.location
    )
    assert effect.cover is DayCover.EMPLOYER
    assert (
        effect.figurative_pay
        == effect.tfr_delta
        == effect.inps_delta
        == effect.irpef_delta
        == 0
    )
    if has_hourly_pay:
        debit, credit = effect.items
        assert isinstance(debit, AbsenceDeduction)
        assert isinstance(credit, AbsenceIntegrationItem)
        # Two hours at 2298.21 / 156; one calendar day is credited.
        assert debit.amount == credit.amount == decision.amount == Decimal("29.46")
        assert debit.absence_days == 2
        assert credit.absence_days == 1
        assert not effect.issues
    else:
        assert not effect.items
        assert decision.amount is None
        assert decision.reason_code == "public_leave_hours_paid_whole"
        assert decision.inputs["hours_not_priced"] == 2
        (notice,) = effect.issues
        assert (notice.code, notice.capability, notice.blocks) == (
            "public_leave_hours_paid_whole",
            "nursing_rests",
            False,
        )


def test_missing_current_quota_blocks_nursing_rests() -> None:
    """A daily quota is required before deciding how the hours are paid."""
    effect = run_handler(handle_public_rest, _RESTS, pay=None)
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (
        "insured_absence_without_daily_quota",
        "nursing_rests",
        True,
    )
