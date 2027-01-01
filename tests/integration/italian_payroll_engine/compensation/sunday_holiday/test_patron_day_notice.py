"""The notice of a patron saint day the employer does not state."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employer.option.models import PATRON_PERMITS
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.services import bundled_policies, calculate_period
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import RunKind
from tests.integration.italian_payroll_engine.sickness.test_handlers import _req

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_LOGISTICA = "logistica-trasporto-confetra-viaggiante"


def _request(
    month: int = 9,
    slug: str = "metalmeccanico-federmeccanica",
    level: str = "C3",
    category: WorkerCategory = WorkerCategory.OPERAIO,
) -> PeriodCalculationRequest:
    return _req(month, slug=slug, level=level, category=category)


def _notices(
    request: PeriodCalculationRequest,
    patron: str | None = None,
    options: dict[str, str] | None = None,
) -> list[CalculationIssue]:
    employer = EmployerProfile(
        headcount=Headcount(50),
        patron_saint_day=patron,
        inps_sector=TaxSector.INDUSTRIA if request.ccnl_id == _LOGISTICA else None,
        options=options or {},
    )
    result = calculate_period(
        replace(request, employer=employer),
        repo=BundledKnowledgeRepository(),
        resolver=bundled_policies(),
    )
    return [i for i in result.issues if i.code == "patron_saint_day_unknown"]


def test_the_notice_names_the_fact_and_does_not_block() -> None:
    """Metalmeccanici art. 9: a day not stated is a provisional notice."""
    (issue,) = _notices(_request())
    assert issue.fact == "patron_saint_day"
    assert issue.capability == "sunday_holiday"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.blocks is False
    assert issue.message == (
        "the CCNL pays a further quota for the patron saint holiday of the "
        "place of work on a Sunday, or on the other days its clause names, "
        "and the day is not stated: the run pays none; state "
        "EmployerProfile.patron_saint_day"
    )


@pytest.mark.parametrize("day", ["09-20", "06-24"])
def test_a_stated_day_gives_no_notice(day: str) -> None:
    """The day is known, in the month of the run or out of it."""
    assert _notices(_request(), day) == []


def test_an_extra_month_run_gives_no_notice() -> None:
    """The thirteenth pays no holiday quota."""
    run = PayrollRun(run_kind=RunKind.THIRTEENTH, month=12, year=2026)
    assert _notices(replace(_request(12), run=run)) == []


@pytest.mark.parametrize(
    ("month", "first", "last", "named"),
    [
        (9, date(2026, 9, 28), None, False),
        (9, date(2026, 9, 27), None, True),
        (9, date(2025, 1, 1), date(2026, 9, 5), False),
        (9, date(2025, 1, 1), date(2026, 9, 6), True),
        (5, date(2026, 5, 31), None, True),
        (2, date(2025, 1, 1), date(2026, 2, 1), True),
    ],
    ids=["after", "last-sunday", "before", "first-sunday", "31-may", "1-february"],
)
def test_the_month_needs_a_sunday_employed(
    month: int, first: date, last: date | None, *, named: bool
) -> None:
    """September 2026 has its Sundays on the 6th, 13th, 20th and 27th."""
    period = EmploymentPeriod(first, last)
    request = replace(_request(month), employment_period=period)
    assert bool(_notices(request)) is named


@pytest.mark.parametrize(
    ("options", "named"),
    [
        ({}, True),
        ({PATRON_PERMITS: "holiday"}, True),
        ({PATRON_PERMITS: "permits"}, False),
    ],
    ids=["default", "holiday", "permits"],
)
def test_permits_in_place_of_the_holiday_give_no_notice(
    options: dict[str, str], *, named: bool
) -> None:
    """Logistica art. 60 c. 7: with the permits no quota is owed."""
    assert bool(_notices(_request(slug=_LOGISTICA), options=options)) is named


@pytest.mark.parametrize(
    ("slug", "level", "category"),
    [
        ("ooss-unsic-confsal", "4", WorkerCategory.IMPIEGATO),
        ("edilizia-ance", "2", WorkerCategory.OPERAIO),
    ],
    ids=["patron-not-paid", "holidays-by-the-hour"],
)
def test_no_patron_quota_gives_no_notice(
    slug: str, level: str, category: WorkerCategory
) -> None:
    """A list without the patron, and the operai whose holidays are hours."""
    assert _notices(_request(9, slug, level, category)) == []
