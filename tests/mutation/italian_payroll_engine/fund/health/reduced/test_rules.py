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
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.fund.health.reduced.rules import (
    _vertical_or_mixed,
    owes_reduced_shares,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId

_CCNL = "pubblici-esercizi-fipe-angem-ristorazione-collettiva"
_SCHOOL = "ristorazione_scolastica"
_HIRED = date(2025, 1, 1)
_FREE = Decimal(0)


def _days(hours: int, days: int = 5) -> tuple[Decimal, ...]:
    return tuple(Decimal(hours) if day < days else _FREE for day in range(7))


_SHORT_DAYS = WorkPattern(weekday_hours=(Decimal(5), *_days(5, 3)[:6]))
_EVERY_DAY = WorkPattern(weekday_hours=_days(4))
_ONE_FULL_DAY = WorkPattern(
    weekday_hours=tuple(Decimal(h) for h in (8, 4, 4, 2, 2, 0, 0))
)
_FULL_DAYS = WorkPattern(weekday_hours=_days(8))
_SCHOOL_MONTHS = WorkPattern(months=frozenset(set(range(1, 13)) - {7, 8}))


def _employment(hours: int, pattern: WorkPattern | None) -> Employment:
    return Employment(
        ccnl_id=_CCNL,
        level_code="6",
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(_HIRED),
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        weekly_hours=WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        work_pattern=pattern,
    )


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
@pytest.mark.parametrize(
    ("year", "month", "subsector", "hours", "pattern", "share"),
    [
        (2026, 12, _SCHOOL, 20, _SHORT_DAYS, "12.00"),
        (2027, 1, _SCHOOL, 20, _SHORT_DAYS, "12.00"),
        (2027, 1, _SCHOOL, 40, _SCHOOL_MONTHS, "12.00"),
        (2027, 1, _SCHOOL, 20, None, "15.00"),
        (2027, 1, _SCHOOL, 40, None, "15.00"),
        (2027, 1, _SCHOOL, 40, _FULL_DAYS, "15.00"),
        (2027, 1, None, 20, _SHORT_DAYS, "15.00"),
        (2027, 1, _SCHOOL, 20, _EVERY_DAY, "15.00"),
        (2027, 1, _SCHOOL, 20, _ONE_FULL_DAY, "15.00"),
    ],
    ids=[
        "before-the-rise",
        "vertical",
        "months-off",
        "horizontal",
        "full-time",
        "full-time-by-day",
        "other-canteen",
        "horizontal-by-day",
        "one-full-day",
    ],
)
def test_the_school_canteens_keep_twelve_euro(
    year: int,
    month: int,
    subsector: str | None,
    hours: int,
    pattern: WorkPattern | None,
    share: str,
) -> None:
    """The share of the employer to Fondo Est."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=_employment(hours, pattern),
            employer=EmployerProfile(
                headcount=Headcount(60),
                contractual_funds=frozenset({"ebt", "fondo_est"}),
                subsector=subsector,
            ),
        )
    )
    paid = [i.amount for i in result.pay_items if i.item_id.startswith("fondo_est_")]
    assert paid[0] == Decimal(share)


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
