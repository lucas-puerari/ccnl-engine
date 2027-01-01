"""Integration checks for the steps of a payroll run."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import OutOfScopeError
from italian_payroll_engine.events import (
    AbsenceEvent,
    BonusEvent,
    LeaveBucket,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import LeaveBalance
from tests.integration.italian_payroll_engine.api.test_sickness_month_quota import (
    _METALMECCANICO,
    _run,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)


def test_bonus_above_ivs_ceiling_requires_contribution_history() -> None:
    """A 200,000 bonus crosses the 2026 ceiling of 122,295 euros."""
    bonus = BonusEvent(event_date=date(2026, 3, 10), amount=Decimal(200_000))
    result = commercio_run(bonus)
    (decision,) = (
        d for d in result.decisions if d.capability == "ivs_ceiling_eligibility"
    )
    assert decision.reason_code == "required_fact_missing"
    assert decision.amount is None


def test_expired_ex_holidays_use_december_pay() -> None:
    """One day at 2025 pay: (2715.28 + 2 * 24.77) * 13 / 360."""
    left = (LeaveBalance(LeaveBucket.EX_FESTIVITA, 2025, Decimal("88.8"), Decimal(0)),)
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        month=2,
        opening=fresh_tax_year(2026, leave_balances=left),
    )
    assert amounts(result, "leave_") == [Decimal("99.84")]


def test_sickness_and_absence_exceeding_pay_have_the_sickness_reason() -> None:
    """The sick days exhaust the month, before the additional unpaid absence."""
    episode = SicknessEpisode("J", date(2026, 7, 1), date(2026, 7, 30))
    absence = AbsenceEvent(date(2026, 7, 31), Decimal(8), Decimal("12.75"))
    with pytest.raises(OutOfScopeError) as raised:
        _run(7, _METALMECCANICO, episode, absence)
    assert raised.value.reason == "sickness_with_unpaid_absence"
