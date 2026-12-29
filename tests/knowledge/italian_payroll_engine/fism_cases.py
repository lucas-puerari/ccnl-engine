"""Runs of 2026 of a school of FISM: a teacher of level VI, 32 hours, by default."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    EmploymentChange,
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.competence.services import calculate_competence_year
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.unit.italian_payroll_engine.builders import year_plan

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.leave.balance.models import LeaveBalance
    from italian_payroll_engine.period.results import PeriodResult

__all__ = [
    "CCNL_ID",
    "NO_ROLES",
    "balance",
    "item",
    "items",
    "school",
    "school_year",
]

CCNL_ID = "scuole-materne-fism"
NO_ROLES: frozenset[str] = frozenset()


def school(
    *events: WorkEvent,
    level: str = "VI",
    month: int = 3,
    hired: date = date(2024, 1, 1),
    ended: date | None = None,
    week: int = 32,
    hours: int | None = None,
    employer: dict[str, Any] | None = None,
    **worker: Any,  # noqa: ANN401
) -> PeriodResult:
    """Return a run of a school of ten employees.

    ``week`` is the full week of the level, ``hours`` the hours of a part-timer;
    ``worker`` replaces fields of the ``Employment``.

    Returns:
        The result of the regular run of ``month``.
    """
    teacher: dict[str, Any] = {
        "ccnl_id": CCNL_ID,
        "level_code": level,
        "category": WorkerCategory.IMPIEGATO,
        "employment_period": EmploymentPeriod(hired, ended),
        "full_time_weekly_hours": WeeklyHours(Decimal(week)),
        "weekly_hours": WeeklyHours(Decimal(hours or week)),
        "roles": NO_ROLES,
    }
    return commercio_run(
        *events,
        month=month,
        employer=EmployerProfile(headcount=Headcount(10), **(employer or {})),
        **(teacher | worker),
    )


def school_year(
    *changes: EmploymentChange,
    level: str = "VI",
    week: int = 32,
    hours: int | None = None,
    hired: date = date(2024, 1, 1),
    ended: date | None = None,
    events: dict[int, tuple[WorkEvent, ...]] | None = None,
) -> dict[str, PeriodResult]:
    """Return the runs of 2026 by the month and kind, ``08-regular`` for August.

    Returns:
        The results of the runs.
    """
    plan = replace(
        year_plan(
            2026,
            CCNL_ID,
            level,
            events=events,
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(hired, ended),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            full_time_weekly_hours=WeeklyHours(Decimal(week)),
            weekly_hours=WeeklyHours(Decimal(hours or week)),
            roles=NO_ROLES,
        ),
        employment_changes=changes,
    )
    year = calculate_competence_year(
        plan, repo=bundled_repository(), resolver=bundled_policies()
    )
    return {
        f"{r.period_id.month:02}-{r.run.run_kind.value}": r
        for r in year.period_results
        if r.run is not None
    }


def balance(result: PeriodResult, bucket: str, year: int) -> LeaveBalance:
    """Return the leave balance of ``bucket`` accrued in ``year``.

    Returns:
        The balance at the end of the run.
    """
    (found,) = (
        b for b in result.leave_balances if (b.bucket.value, b.year) == (bucket, year)
    )
    return found


def items(result: PeriodResult, part: str) -> list[Decimal]:
    """Return the amounts of the pay items whose id holds ``part``.

    Returns:
        The amounts, in the order of the run.
    """
    return [i.amount for i in result.pay_items if part in i.item_id]


def item(result: PeriodResult, part: str) -> Decimal:
    """Return the amount of the one pay item whose id holds ``part``.

    Returns:
        The amount.
    """
    (amount,) = items(result, part)
    return amount
