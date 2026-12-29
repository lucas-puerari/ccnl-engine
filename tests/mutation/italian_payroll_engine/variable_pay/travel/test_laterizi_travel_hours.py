"""Hand oracle: the Laterizi trasferta of the impiegati, hours of travel.

Art. 89: "a) un'indennità pari al 35% della retribuzione oraria normale
calcolata ai sensi dell'art. 23 per le ore di viaggio effettivamente
compiute oltre l'orario di lavoro contrattuale; b) un'indennità pari al 15%
della normale retribuzione giornaliera nel caso che la missione si protragga
oltre le 12 ore"; none within the comune.  Level B, March 2026: minimo
1,649.08, contingenza 521.40, EDR 10.33.

- hourly base (art. 23, minimo and contingenza over 174): 2,170.48 / 174 =
  12.474023; 3 hours of travel: 3 x 0.35 x 12.474023 = 13.0977 -> 13.10;
- daily share past 12 hours: 2,180.81 x 0.15 / 26 = 12.5816 -> 12.58;
- 14 hours away and 3 of travel: 25.68; 10 hours away and 3 of travel: 13.10;
- an operaio, or within the comune: none.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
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
    hours: str,
    travel: str | None,
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
    *,
    outside: bool = True,
) -> PeriodResult:
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=outside,
        meals_lodging="both",
        hours_away=Decimal(hours),
        travel_hours=None if travel is None else Decimal(travel),
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="laterizi-industria-f021",
        level_code="B",
        opening_state=PeriodState.zero(),
        events=(event,),
        category=category,
    )
    return calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )


def _gross(hours: str, travel: str | None, **kwargs: object) -> object:
    result = _run(hours, travel, **kwargs)  # type: ignore[arg-type]
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    return decision.inputs["daily_amount"]


@pytest.mark.census("laterizi-industria-f021")
@pytest.mark.parametrize(
    ("hours", "travel", "kwargs", "gross"),
    [
        ("14", "3", {}, "25.68"),
        ("10", "3", {}, "13.10"),
        ("14", "0", {}, "12.58"),
        ("14", "3", {"category": WorkerCategory.OPERAIO}, "0"),
        ("14", "3", {"outside": False}, "0"),
    ],
    ids=["14h", "10h", "no-travel", "operaio", "comune"],
)
def test_the_hours_of_travel_on_top_of_the_daily_share(
    hours: str, travel: str, kwargs: dict[str, object], gross: str
) -> None:
    """35% of the hourly base for each hour of travel, plus the 15% past 12 hours."""
    assert _gross(hours, travel, **kwargs) == Decimal(gross)


def test_the_hours_of_travel_alone_must_be_stated() -> None:
    """Under 12 hours away the day pays nothing else: the run asks for them."""
    with pytest.raises(MissingRuleError, match="hours of travel"):
        _run("10", None)


def test_the_hours_of_travel_not_stated_raise_a_notice() -> None:
    """The 12.58 of the day is paid alone; the notice names the field."""
    result = _run("14", None)
    (notice,) = (i for i in result.issues if i.code == "travel_hours_unstated")

    assert _gross("14", None) == Decimal("12.58")
    assert not notice.blocks
    assert "35%" in notice.message
    assert "TravelAllowanceEvent.travel_hours" in notice.message
    assert not any(i.code == "travel_hours_unstated" for i in _run("14", "0").issues)
