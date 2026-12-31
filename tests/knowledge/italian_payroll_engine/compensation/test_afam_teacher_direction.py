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


@pytest.mark.parametrize(
    ("role", "expected"),
    [
        pytest.param("teacher_director", ["289.56"], id="director"),
        pytest.param("teacher_director_isia", ["203.48"], id="isia"),
        pytest.param(None, [], id="teacher"),
    ],
)
def test_fixed_teacher_direction(role: str | None, expected: list[str]) -> None:
    """Base ITL 4,728,000, and 2,000,000 more in conservatories and academies.

    6,728,000 / 1,936.27 / 12 = EUR 289.56; the base alone is EUR 203.48.
    """
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            ccnl_id="afam-aran",
            level_code="DOCENTE_PRIMA_FASCIA",
            period_id=PeriodId(year=2026, month=4),
            payment_date=date(2026, 4, 27),
            opening_state=PeriodState.zero(),
            roles=frozenset() if role is None else frozenset({role}),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    amounts = [
        i.amount
        for i in result.pay_items
        if getattr(i, "allowance_code", None)
        in {"TEACHER_DIRECTION_FIXED", "TEACHER_DIRECTION_ISIA"}
    ]
    assert amounts == [Decimal(amount) for amount in expected]
