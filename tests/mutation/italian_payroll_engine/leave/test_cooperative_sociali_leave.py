"""Cooperative sociali art. 54.2 and 60: the leave a year accrues.

Art. 60: 26 days of ferie and 4 days of permesso for the abolished
festivities.  Art. 54.2: the night workers take 26 hours a year more as
paid permits; the other workers none.  The yearly twelfths of a credited
month are the yearly amounts.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.leave.permit.models import PermitHours
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


def _twelfths(roles: frozenset[str]) -> dict[LeaveBucket, Decimal]:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="cooperative-sociali",
            level_code="D2",
            opening_state=PeriodState.zero(),
            roles=roles,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    return {
        b.bucket: b.accrued_twelfths
        for b in result.closing_state.accrual.leave.balances
    }


@pytest.mark.census("cooperative-sociali")
@pytest.mark.parametrize(
    ("roles", "rol"),
    [(frozenset(), Decimal(0)), (frozenset({"lavoratore_notturno"}), Decimal(26))],
)
def test_only_the_night_worker_accrues_the_26_hours(
    roles: frozenset[str], rol: Decimal
) -> None:
    """26 days of ferie and 4 of permesso each; 26 ROL hours for the role."""
    assert _twelfths(roles) == {
        LeaveBucket.FERIE: Decimal(26),
        LeaveBucket.ROL: rol,
        LeaveBucket.GIORNATE_PERMESSO: Decimal(4),
    }


def test_a_bucket_may_have_no_base_hours() -> None:
    """A tier of 0 hours is valid: the hours come from its extra hours."""
    assert PermitHours(hours=Decimal(0)).hours == Decimal(0)
