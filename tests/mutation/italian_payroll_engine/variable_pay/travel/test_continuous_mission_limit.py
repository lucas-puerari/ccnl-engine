"""Exercise the mission counter independently of payroll posting."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.travel.inputs import (
    DocumentedRefund,
    TravelAllowanceEvent,
)
from italian_payroll_engine.working_time.travel.receipts.models import MissionLimit
from italian_payroll_engine.working_time.travel.receipts.rules import (
    mission_cutoff,
    paid_mission_days,
)

_LIMIT = MissionLimit.model_validate({"days": 240, "provenance": {"status": "missing"}})
_DAY = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("day", "expected"), [(None, 3), (238, 3), (239, 2), (240, 1), (241, 0)]
)
def test_continuous_mission_day_is_inclusive(day: int | None, expected: int) -> None:
    """The cut applies after day 240, not from its first hour."""
    event = TravelAllowanceEvent(_DAY, 3, True, "none", mission_day=day)
    assert paid_mission_days(event, _LIMIT) == expected


def test_a_long_mission_requires_its_continuous_day() -> None:
    """A declared long stay cannot silently restart the counter."""
    event = TravelAllowanceEvent(_DAY, 3, True, "none", mission_over_two_months=True)
    with pytest.raises(InvalidInputError, match="first day of this continuous stay"):
        paid_mission_days(event, _LIMIT)


def test_mileage_must_be_split_at_the_cutoff() -> None:
    """Do not prorate a lump sum whose actual distribution is unknown."""
    event = TravelAllowanceEvent(
        _DAY, 3, True, "none", mission_day=239, mileage_reimbursement=Decimal(50)
    )
    with pytest.raises(InvalidInputError, match="split actual mileage costs"):
        paid_mission_days(event, _LIMIT)
    allowed = TravelAllowanceEvent(
        _DAY, 2, True, "none", mission_day=239, mileage_reimbursement=Decimal(30)
    )
    denied = TravelAllowanceEvent(
        _DAY, 1, True, "none", mission_day=241, mileage_reimbursement=Decimal(20)
    )
    assert paid_mission_days(allowed, _LIMIT) == 2
    assert paid_mission_days(denied, _LIMIT) == 0


@pytest.mark.parametrize(
    "event",
    [
        TravelAllowanceEvent(_DAY, 1, True, "none", mission_day=241, relocation=True),
        TravelAllowanceEvent(
            _DAY, 1, False, "none", mission_day=241, not_travelled=True
        ),
        TravelAllowanceEvent(
            _DAY,
            1,
            True,
            "none",
            mission_day=241,
            documented_refund=DocumentedRefund(
                "leave_recall", Decimal(30), Decimal(30)
            ),
        ),
    ],
)
def test_other_payments_do_not_inherit_the_mission_limit(
    event: TravelAllowanceEvent,
) -> None:
    """Transfers, non-travel payments and separately coded refunds are not this stay."""
    assert paid_mission_days(event, _LIMIT) == 1


def test_the_cutoff_is_explained() -> None:
    """Three days from day 239 of 240 leave two payable days."""
    event = TravelAllowanceEvent(_DAY, 3, True, "none", mission_day=239)
    decision = mission_cutoff(event, _LIMIT, 2, "v1")
    assert decision.capability == "travel_allowance"
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "continuous_mission_limit"
    assert decision.rule == (
        "work_rules.travel_allowance.mission_expenses.continuous_limit"
    )
    assert decision.rule_version == "v1"
    assert decision.source is _LIMIT.provenance.location
    assert decision.inputs == {"limit": "240", "declared_days": "3", "paid_days": "2"}
