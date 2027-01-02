"""Dates and unresolved treatment of Sunday holidays."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.sunday_holiday.rules import (
    clause_of,
    day_divisor,
    sundays,
    unsourced,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_DOMESTIC = "lavoro-domestico-non-convivente"


def _request(
    ccnl_id: str, level_code: str, year: int, month: int
) -> PeriodCalculationRequest:
    """Build a regular monthly request with no employer-specific conditions.

    Returns:
        The request before any facts specific to the case are set.
    """
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        ccnl_id=ccnl_id,
        level_code=level_code,
        period_id=PeriodId(year, month),
        payment_date=date(year, month, 27),
    )


def _context(request: PeriodCalculationRequest) -> RunContext:
    """Resolve the request without calculating a payslip.

    Returns:
        The run context from bundled agreements and policies.
    """
    return build_context(request, bundled_repository(), bundled_policies())


@pytest.mark.parametrize(("hired", "owed"), [(27, True), (28, True), (29, False)])
def test_anec_lists_easter_sunday_for_workers_in_service(
    hired: int, *, owed: bool
) -> None:
    """Art. 61 names Easter, 28 March 2027, including the worker hired on the day."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        ccnl_id="esercizi-cinematografici-anec",
        level_code="3",
        period_id=PeriodId(2027, 3),
        payment_date=date(2027, 3, 27),
        employment_period=EmploymentPeriod(date(2027, 3, hired)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    assert sundays(ctx) == ([("easter", date(2027, 3, 28))] if owed else [])


@pytest.mark.parametrize("unpayable", [True, False])
def test_a_sourced_holiday_stays_open_if_no_divisor_applies(*, unpayable: bool) -> None:
    """Even the statutory 25 April entitlement is unresolved without a daily divisor."""
    clause = present(load_ccnl("commercio-confcommercio").work_rules).sunday_holidays
    assert clause is not None

    assert (
        unsourced(clause, [("04-25", date(2027, 4, 25))], unpayable=unpayable)
        is unpayable
    )


@pytest.mark.parametrize(
    ("ccnl_id", "level", "day", "rest"),
    [
        ("commercio-confcommercio", "4", date(2027, 11, 7), Weekday.SUNDAY),
        ("turismo-federalberghi", "4", date(2026, 11, 4), Weekday.WEDNESDAY),
        ("pulizia-artigianato-confartigianato", "3", date(2027, 11, 7), Weekday.SUNDAY),
    ],
    ids=["first-sunday", "fixed-date-on-rest", "rest-clause-keeps-sunday"],
)
def test_november_observance_follows_the_clause(
    ccnl_id: str, level: str, day: date, rest: Weekday
) -> None:
    """L. 54/1977 uses the first Sunday; Turismo art. 128 c. 4 uses the 4th."""
    request = replace(_request(ccnl_id, level, day.year, 11), weekly_rest_day=rest)

    assert sundays(_context(request)) == [("11-04", day)]


@pytest.mark.parametrize(
    ("month", "hire", "works_monday", "expected"),
    [
        (3, date(2026, 3, 2), False, [("patron", date(2026, 3, 2))]),
        (3, date(2026, 3, 3), False, []),
        (2, date(2026, 2, 1), False, []),
        (3, date(2026, 3, 2), True, []),
    ],
    ids=["unworked-at-hire", "before-hire", "next-month", "worked"],
)
def test_patron_on_an_unworked_weekday_counts_only_in_employment_and_month(
    month: int, hire: date, *, works_monday: bool, expected: list[tuple[str, date]]
) -> None:
    """Lavoro domestico art. 16: Monday 2 March 2026 can qualify without hours."""
    request = _request(_DOMESTIC, "BS", 2026, month)
    weekday_hours = (8,) * 5 + (0, 0) if works_monday else (0, 10, 10, 10, 10, 0, 0)
    request = replace(
        request,
        employer=replace(request.employer, patron_saint_day="03-02"),
        employment_period=EmploymentPeriod(hire),
        weekly_hours=WeeklyHours(Decimal(40)),
        work_pattern=WorkPattern(tuple(Decimal(h) for h in weekday_hours)),
    )

    assert sundays(_context(request)) == expected


def test_domestic_work_counts_a_national_holiday_on_an_unworked_saturday() -> None:
    """Art. 16 pays Saturday 25 April 2026 when the worker has no Saturday hours."""
    request = replace(
        _request(_DOMESTIC, "BS", 2026, 4),
        weekly_hours=WeeklyHours(Decimal(40)),
        work_pattern=WorkPattern((Decimal(8),) * 5 + (Decimal(0),) * 2),
    )

    assert sundays(_context(request)) == [("04-25", date(2026, 4, 25))]


def test_clause_omits_august_15_for_an_ineligible_textile_subsector() -> None:
    """Tessile SMI restricts 15 August to named subsectors, not wool (lana)."""
    request = _request("tessile-smi", "4", 2026, 8)
    ctx = _context(
        replace(request, employer=replace(request.employer, subsector="lana"))
    )

    clause = clause_of(ctx)

    assert clause is not None
    assert "08-15" not in clause.holidays
    assert "04-25" in clause.holidays


def test_clause_retains_only_statutory_holidays_for_covered_chemical_shift() -> None:
    """Chimica art. 11 grants only the statutory Sunday quotas for this shift."""
    request = _request("chimica-farmaceutica-federchimica", "D1", 2026, 11)
    ctx = _context(replace(request, roles=frozenset({"turno_semicontinuo"})))

    clause = clause_of(ctx)

    assert clause is not None
    assert set(clause.holidays) == {"04-25", "05-01", "06-02"}


@pytest.mark.parametrize(
    ("ccnl_id", "level", "expected"),
    [
        ("portieri-fabbricati-confedilizia", "B4", Decimal(173) / (Decimal(40) / 6)),
        ("autoscuole-unasca", "4", Decimal(22)),
    ],
    ids=["hourly-weekly-sixth", "agreement-absence-method"],
)
def test_day_divisor_prefers_the_hourly_week_share_to_the_absence_method(
    ccnl_id: str, level: str, expected: Decimal
) -> None:
    """Portieri art. 79 uses 173/(40 / 6); Autoscuole art. 13 uses 22 for five days."""
    request = replace(
        _request(ccnl_id, level, 2026, 4),
        weekly_hours=WeeklyHours(Decimal(40)),
        full_time_week_days=5,
    )
    ctx = _context(request)

    assert day_divisor(ctx, clause_of(ctx)) == expected
