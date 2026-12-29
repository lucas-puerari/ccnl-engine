"""Hand oracle: the Tessile moda artigianato trasferta, by sector and category.

Art. 85 (stesura 16 July 2024, PDF pp. 112-113, sha256
a42631366ff40865c48517ad61ee7b93002a1a938945946741cff3161d30f310).  Level 4
of the chimica-vetro table from 1 October 2026: 1,818.74 a month, a new hire
with no increment, so pay and minimo agree; over 25 it is 72.7496 a day.

- chimica, a mission over 12 hours: 50%, 36.3748 -> 36.37; after the first
  month 35%, 25.4624 -> 25.46; up to 12 hours: none;
- vetro operai, a mission over 24 hours: 20%, 14.5499 -> 14.55; after the
  first month 15%, 10.9124 -> 10.91; up to 24 hours: none;
- vetro impiegati: 40% up to day 6, 29.0998 -> 29.10; 25% from day 7,
  18.1874 -> 18.19; 20% from day 31 or for habitual travel, 14.55;
- tessile and ceramica: the diaria agreed locally, the caller's amount;
  without it none, with a notice that does not block.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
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

_CCNL = "tessile-moda-artigianato-confartigianato"
_DAY = date(2026, 10, 12)
_IMPIEGATO = WorkerCategory.IMPIEGATO
_OPERAIO = WorkerCategory.OPERAIO


def _run(
    subsector: str | None,
    category: WorkerCategory,
    level: str = "4",
    **facts: object,
) -> PeriodResult:
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        **facts,  # type: ignore[arg-type]
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10), subsector=subsector),
        period_id=PeriodId(year=2026, month=10),
        payment_date=date(2026, 10, 28),
        ccnl_id=_CCNL,
        level_code=level,
        category=category,
        opening_state=PeriodState.zero(),
        events=(event,),
    )
    return calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )


def _daily(result: PeriodResult) -> object:
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "travel_allowance"
        and d.reason_code != "caller_supplied_amount"
    )
    return decision.inputs["daily_amount"]


def _codes(result: PeriodResult) -> set[str]:
    return {issue.code for issue in result.issues}


@pytest.mark.parametrize(
    ("subsector", "category", "facts", "daily"),
    [
        ("chimica", _OPERAIO, {"mission_hours": Decimal(13)}, "36.37"),
        ("chimica", _IMPIEGATO, {"mission_hours": Decimal(13)}, "36.37"),
        (
            "chimica",
            _OPERAIO,
            {"mission_hours": Decimal(800), "mission_over_month": True},
            "25.46",
        ),
        ("chimica", _OPERAIO, {"mission_hours": Decimal(12)}, "0"),
        ("vetro", _OPERAIO, {"mission_hours": Decimal(25)}, "14.55"),
        (
            "vetro",
            _OPERAIO,
            {"mission_hours": Decimal(800), "mission_over_month": True},
            "10.91",
        ),
        ("vetro", _OPERAIO, {"mission_hours": Decimal(24)}, "0"),
        (
            "vetro",
            _IMPIEGATO,
            {"mission_hours": Decimal(13), "mission_day": 6},
            "29.10",
        ),
        (
            "vetro",
            _IMPIEGATO,
            {"mission_hours": Decimal(200), "mission_day": 7},
            "18.19",
        ),
        (
            "vetro",
            _IMPIEGATO,
            {"mission_hours": Decimal(800), "mission_day": 30},
            "18.19",
        ),
        (
            "vetro",
            _IMPIEGATO,
            {"mission_hours": Decimal(800), "mission_day": 31},
            "14.55",
        ),
        (
            "vetro",
            _IMPIEGATO,
            {"mission_hours": Decimal(13), "mission_day": 1, "habitual_travel": True},
            "14.55",
        ),
        ("vetro", _IMPIEGATO, {"mission_hours": Decimal(12), "mission_day": 1}, "0"),
    ],
)
def test_the_diaria_of_chimica_and_vetro(
    subsector: str,
    category: WorkerCategory,
    facts: dict[str, object],
    daily: str,
) -> None:
    """Chimica 50%, vetro operai 20% past 24 hours, vetro impiegati by day."""
    result = _run(subsector, category, "4", **facts)

    assert _daily(result) == Decimal(daily)
    assert "travel_diaria_agreed" not in _codes(result)


@pytest.mark.parametrize(
    ("subsector", "level"), [(None, "4"), ("calzaturiero", "4"), ("ceramica", "C")]
)
def test_an_agreed_diaria_is_the_callers(subsector: str | None, level: str) -> None:
    """Tessile and ceramica: none without the amount, with a notice."""
    unpriced = _run(subsector, _OPERAIO, level)
    priced = _run(subsector, _OPERAIO, level, daily_amount=Decimal(30))

    assert _daily(unpriced) == Decimal(0)
    (notice,) = (i for i in unpriced.issues if i.code == "travel_diaria_agreed")
    assert not notice.blocks
    assert "the diaria of the employer's sector to an agreement" in notice.message
    assert notice.capability == "travel_allowance"
    assert _daily(priced) == Decimal(30)
    assert "travel_diaria_agreed" not in _codes(priced)


def test_the_5s_increment_of_16_01_is_of_vetro_only() -> None:
    """Art. 67: '5° S 16,01 solo settore vetro'; chimica 5s takes level 5's."""
    increments = load_ccnl(_CCNL).parameters.seniority_increments_by_subsector

    def amount(subsector: str, level: str) -> object:
        series = increments[subsector].amount_by_level[level]
        return series.value_at(date(2026, 10, 1))

    assert amount("vetro", "5s") == Decimal("16.01")
    assert amount("chimica", "5s") == Decimal("15.49")
    assert amount("vetro", "5") == amount("chimica", "5") == Decimal("15.49")
