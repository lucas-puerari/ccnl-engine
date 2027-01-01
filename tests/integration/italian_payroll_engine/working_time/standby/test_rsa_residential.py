"""RSA AIOP residential reperibilità: art. 55 of 2012 and art. 60 of 2026.

"un'indennità fissa mensile lorda di euro 79,47 [...] aventi carattere di
occasionalità e per periodi non superiori ai 10 giorni al mese tale indennità
verrà sostituita da un'indennità lorda giornaliera di euro 6,16."
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import StandbyEvent, StandbyKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId


def _pay(event: StandbyEvent, ccnl_id: str = "rsa-aiop") -> Decimal | None:
    day = event.event_date
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=day.year, month=day.month),
            payment_date=date(day.year, day.month, 27),
            ccnl_id=ccnl_id,
            level_code="D2" if ccnl_id == "cooperative-sociali" else "C",
            opening_state=PeriodState.zero(),
            events=(event,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (decision,) = [d for d in result.decisions if d.capability == "standby"]
    return decision.amount


@pytest.mark.census("rsa-aiop")
@pytest.mark.parametrize(
    ("kind", "quantity", "day", "amount"),
    [
        (StandbyKind.RESIDENTIAL_MONTH, 1, date(2026, 3, 1), "79.47"),
        (StandbyKind.RESIDENTIAL_DAY, 4, date(2026, 3, 1), "24.64"),
        (StandbyKind.RESIDENTIAL_DAY, 10, date(2027, 2, 1), "61.60"),
    ],
)
def test_the_residential_rates(
    kind: StandbyKind, quantity: int, day: date, amount: str
) -> None:
    """79.47 a month; 6.16 a day, before and after the renewal."""
    assert _pay(StandbyEvent(day, kind, Decimal(quantity))) == Decimal(amount)


def test_a_call_is_refused() -> None:
    """The work of a call is overtime of its own."""
    event = StandbyEvent(
        date(2026, 3, 1), StandbyKind.RESIDENTIAL_DAY, Decimal(1), calls=1
    )
    with pytest.raises(MissingRuleError, match="residential standby"):
        _pay(event)


def test_a_ccnl_without_it_refuses_the_month() -> None:
    """Cooperative sociali pays a night, not a residential month."""
    event = StandbyEvent(date(2026, 3, 1), StandbyKind.RESIDENTIAL_MONTH, Decimal(1))
    with pytest.raises(MissingRuleError, match="month of residential standby"):
        _pay(event, "cooperative-sociali")
