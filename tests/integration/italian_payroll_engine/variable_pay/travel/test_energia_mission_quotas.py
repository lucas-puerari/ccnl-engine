"""Hand oracle: the Energia trasferta, whole quotas of the mission hours.

Art. 42: 24% "calcolata su Minimo e C.R.E.A.", the quota giornaliera over
21 (art. 33); "da 0 a 12 ore: nessuna quota; da oltre 12 ore fino a 36 ore:
una quota; da oltre 36 fino a 60 ore: due quote"; "non inferiore al numero
dei pernottamenti"; 1.5 past 15 hours without an overnight stay; one more
quota on part of a non-working day.  Level 4-2, March 2026: minimo 2,596.61
and C.R.E.A. 106.79, 2,703.40; one quota 2,703.40 x 0.24 / 21 = 30.8960.

- 10 hours: none;
- 14 hours, no overnight stay: 30.90;
- 16 hours, no overnight stay: 1.5 quotas, 46.3440 -> 46.34;
- 30 hours, one night: 30.90;
- 40 hours, one night: 2 quotas, 61.7920 -> 61.79;
- 36 hours over 3 days, two nights: at least 2 quotas, 61.79;
- 14 hours on part of a day off: 2 quotas, 61.79.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_DAY = date(2026, 3, 10)


def _run(
    hours: str | None,
    *,
    overnight: bool = False,
    mission_days: int = 1,
    rest_day_part: bool = False,
) -> PeriodResult:
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        mission_hours=None if hours is None else Decimal(hours),
        overnight=overnight,
        mission_days=mission_days,
        rest_day_part=rest_day_part,
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="energia-petrolio-confindustria",
        level_code="4-2",
        opening_state=PeriodState.zero(),
        events=(event,),
    )
    return calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )


def _daily(hours: str, **facts: object) -> object:
    result = _run(hours, **facts)  # type: ignore[arg-type]
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    return decision.inputs["daily_amount"]


@pytest.mark.parametrize(
    ("hours", "facts", "daily"),
    [
        ("10", {}, "0"),
        ("14", {}, "30.90"),
        ("16", {}, "46.34"),
        ("30", {"overnight": True, "mission_days": 2}, "30.90"),
        ("40", {"overnight": True, "mission_days": 2}, "61.79"),
        ("36", {"overnight": True, "mission_days": 3}, "61.79"),
        ("14", {"rest_day_part": True}, "61.79"),
    ],
    ids=["10h", "14h", "16h-no-night", "30h", "40h", "two-nights", "day-off"],
)
def test_the_quotas_of_the_mission(
    hours: str, facts: dict[str, object], daily: str
) -> None:
    """The quotas of the mission hours times 24% of minimo and C.R.E.A. / 21."""
    assert _daily(hours, **facts) == Decimal(daily)


def test_the_mission_hours_must_be_stated() -> None:
    """Without the mission hours the run is refused, naming them."""
    with pytest.raises(MissingRuleError, match="hours of the whole mission"):
        _run(None)
