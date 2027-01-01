"""Which workers take the reduced shares of a contractual fund.

Fondo Est, regulation in force from 26 November 2026, par. 4.1.2: "per le sole
aziende del settore della cd. 'Ristorazione collettiva scolastica' e
limitatamente ai lavoratori con contratto a tempo parziale verticale e misto,
l'importo del contributo rimarrà congelato a 12 euro mensili pro-capite fino al
31 dicembre 2028".  The other workers owe 15 from January 2027.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.fund.health.reduced.rules import (
    _vertical_or_mixed,
    owes_reduced_shares,
)
from italian_payroll_engine.inputs import (
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId

_CCNL = "pubblici-esercizi-fipe-angem-ristorazione-collettiva"
_SCHOOL = "ristorazione_scolastica"
_FREE = Decimal(0)


def _days(hours: int, days: int = 5) -> tuple[Decimal, ...]:
    return tuple(Decimal(hours) if day < days else _FREE for day in range(7))


_SHORT_DAYS = WorkPattern(weekday_hours=(Decimal(5), *_days(5, 3)[:6]))
_EVERY_DAY = WorkPattern(weekday_hours=_days(4))


def _request_with_days(
    hours: int, days: int, full_days: int
) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        period_id=PeriodId(2027, 1),
        payment_date=date(2027, 1, 27),
        ccnl_id=_CCNL,
        level_code="6",
        employer=EmployerProfile(headcount=Headcount(60), subsector=_SCHOOL),
        weekly_hours=WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        full_time_week_days=full_days,
        work_pattern=WorkPattern(weekday_hours=_days(hours // days, days)),
    )


def test_full_time_hours_on_fewer_days_are_not_reduced() -> None:
    """Four ten-hour days still total the full-time 40-hour week."""
    assert not _vertical_or_mixed(_request_with_days(40, 4, 5))


def test_five_working_days_are_vertical_against_a_six_day_week() -> None:
    """Twenty hours over five days is vertical when full time has six days."""
    assert _vertical_or_mixed(_request_with_days(20, 5, 6))


@pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")
def test_the_fifteen_euro_start_again_in_2029() -> None:
    """The last month at 12 is December 2028."""
    funds = load_ccnl(_CCNL).parameters.health_funds
    (est,) = (f for f in funds if f.code == "fondo_est")
    assert est.reduced_employer is not None
    share = est.reduced_employer.monthly
    assert share is not None
    days = (date(2018, 12, 31), date(2028, 12, 31), date(2029, 1, 1))
    assert [share.value_at(day) for day in days] == [11, 12, 15]


@pytest.mark.parametrize(
    ("limit", "hours", "subsector", "pattern", "reduced"),
    [
        (Decimal(20), 19, None, None, True),
        (Decimal(20), 20, None, None, True),
        (Decimal(20), 21, None, None, False),
        (Decimal(20), None, None, None, False),
        (None, 19, None, None, False),
        (Decimal(20), 24, _SCHOOL, _SHORT_DAYS, True),
        (Decimal(20), 24, "bar", _SHORT_DAYS, False),
        (Decimal(20), 24, _SCHOOL, _EVERY_DAY, False),
    ],
)
def test_the_two_clauses_that_reduce_a_share(
    limit: Decimal | None,
    hours: int | None,
    subsector: str | None,
    pattern: WorkPattern | None,
    *,
    reduced: bool,
) -> None:
    """At most the hours of the clause, or the sub-sector and the pattern."""
    fund = SimpleNamespace(
        reduced_up_to_weekly_hours=limit,
        reduced_pattern_subsectors=frozenset({_SCHOOL}),
    )
    request = SimpleNamespace(
        weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        full_time_week_days=None,
        work_pattern=pattern,
        employer=SimpleNamespace(subsector=subsector),
    )

    assert owes_reduced_shares(fund, request) is reduced  # type: ignore[arg-type]
