"""Runs of 2026 of a worker of the Area Meccanica artigianato, by sector."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING, Any

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

__all__ = ["HALF_TIME", "METAL_CRAFTS", "crafts_run", "posted"]

METAL_CRAFTS = "metalmeccanico-artigianato"
HALF_TIME: dict[str, Any] = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}


def crafts_run(
    *events: WorkEvent,
    sector: str | None = "metalmeccanica",
    level: str = "4",
    category: WorkerCategory | None = WorkerCategory.OPERAIO,
    month: int = 3,
    firm: dict[str, Any] | None = None,
    **fields: Any,  # noqa: ANN401
) -> PeriodResult:
    """Return a run of a crafts firm of ten workers, hired on 1 January 2020.

    ``fields`` replaces fields of the ``Employment``, ``firm`` adds facts of the
    ``EmployerProfile``.

    Returns:
        The regular run of ``month``, March 2026 by default.
    """
    return commercio_run(
        *events,
        month=month,
        employer=EmployerProfile(
            headcount=Headcount(10), subsector=sector, **(firm or {})
        ),
        ccnl_id=METAL_CRAFTS,
        level_code=level,
        category=category,
        **fields,
    )


def posted(result: PeriodResult) -> dict[str, Decimal]:
    """Return the amounts of the run by item, without the name of the run.

    Returns:
        ``base_salary``, ``seniority``, ``evt0``, ``evt0_hours``...
    """
    found: dict[str, Decimal] = {}
    for item in result.pay_items:
        head, _, tail = item.item_id.partition("2026-")
        found[(head.rstrip("_") or tail.partition("_")[2])] = item.amount
    return found
