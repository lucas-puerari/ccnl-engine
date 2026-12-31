"""The fixed teacher-director allowance from 1999 CCNI Table B."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("afam-aran")


@pytest.mark.parametrize("director", [True, False], ids=["director", "teacher"])
def test_fixed_teacher_direction(director: bool) -> None:
    """ITL 4,728,000 / 1,936.27 / 12 rounds to EUR 203.48."""
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            ccnl_id="afam-aran",
            level_code="DOCENTE_PRIMA_FASCIA",
            period_id=PeriodId(year=2026, month=4),
            payment_date=date(2026, 4, 27),
            opening_state=PeriodState.zero(),
            roles=frozenset({"teacher_director"} if director else ()),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    amounts = [
        i.amount
        for i in result.pay_items
        if getattr(i, "allowance_code", None) == "TEACHER_DIRECTION_FIXED"
    ]
    assert amounts == ([Decimal("203.48")] if director else [])
