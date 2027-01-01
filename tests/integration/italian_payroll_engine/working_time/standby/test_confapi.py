"""Unionmeccanica-Confapi art. 28: reperibilità by group of levels.

Verbale of 17 June 2026, from 1 June 2026, level 4 (group "4° e 5°
livello"): 16 h giorno lavorato 7.00, 24 h giorno libero 10.97, 6 gg 45.96;
an hour 7.00 / 16 = 0.4375, eight hours 3.50; 5.00 euro for each call
followed by an intervention (CCNL 2017 p. 99).  Verbale of 19 June 2025,
from 1 June 2025, level 2: 16 h 5.76; level 7: 24 h festive 13.66.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


def _run(level: str, month: int, *events: StandbyEvent) -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(30)),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 27),
            ccnl_id="metalmeccanico-confapi",
            level_code=level,
            opening_state=PeriodState.zero(),
            events=events,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _standby(result: PeriodResult) -> list[Decimal | None]:
    return [d.amount for d in result.decisions if d.capability == "standby"]


def test_level_four_in_june_2026() -> None:
    """7.00 a worked day, 10.97 a free day, 45.96 a week, 8 hours 3.50."""
    result = _run(
        "4",
        6,
        StandbyEvent(date(2026, 6, 3), StandbyKind.WORKED_DAY, Decimal(1)),
        StandbyEvent(date(2026, 6, 6), StandbyKind.REST_DAY, Decimal(1)),
        StandbyEvent(date(2026, 6, 8), StandbyKind.WEEK, Decimal(1)),
        StandbyEvent(date(2026, 6, 20), StandbyKind.HOURS, Decimal(8)),
    )
    assert _standby(result) == [
        Decimal("7.00"),
        Decimal("10.97"),
        Decimal("45.96"),
        Decimal("3.50"),
    ]


def test_the_call_fee_and_the_june_2025_rates() -> None:
    """May 2026 still has the 2025 rates: level 2, a worked day 5.76 and two calls."""
    result = _run(
        "2",
        5,
        StandbyEvent(date(2026, 5, 4), StandbyKind.WORKED_DAY, Decimal(1), calls=2),
    )
    assert sum(a for a in _standby(result) if a is not None) == Decimal("15.76")


def test_above_the_fifth_level_on_a_holiday() -> None:
    """Level 7, 24 hours on a holiday in May 2026: 13.66."""
    result = _run(
        "7", 5, StandbyEvent(date(2026, 5, 1), StandbyKind.HOLIDAY, Decimal(1))
    )
    assert _standby(result) == [Decimal("13.66")]
