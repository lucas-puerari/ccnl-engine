"""RSA AIOP pronta disponibilità: art. 53 of 2012 and art. 58 of 2026.

12 hours pay 15.00 euro until 10 December 2026 (agreement of 22 October
2013) and 17.00 from 11 December; a shorter turn is paid pro rata, "maggiorata
del 10%" only under the CCNL of 10 December 2026.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import StandbyEvent, StandbyKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("rsa-aiop")


def _pay(day: date, hours: int) -> Decimal | None:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=day.year, month=day.month),
            payment_date=date(day.year, day.month, 27),
            ccnl_id="rsa-aiop",
            level_code="C",
            opening_state=PeriodState.zero(),
            events=(StandbyEvent(day, StandbyKind.HOURS, Decimal(hours)),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (decision,) = [d for d in result.decisions if d.capability == "standby"]
    return decision.amount


@pytest.mark.parametrize(
    ("day", "hours", "amount"),
    [
        (date(2026, 12, 5), 12, "15.00"),
        (date(2026, 12, 5), 6, "7.50"),  # 15.00 / 12 * 6
        (date(2026, 12, 11), 6, "9.35"),  # 17.00 / 12 * 6 * 1.10
        (date(2026, 12, 20), 12, "17.00"),
    ],
)
def test_the_turn_rates(day: date, hours: int, amount: str) -> None:
    """The rate of the day of the turn; the premium only from the renewal."""
    assert _pay(day, hours) == Decimal(amount)
