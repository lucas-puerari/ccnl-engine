"""Runs of 2026 of a worker of the Area Meccanica artigianato, by sector."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ccnl_engine import EmployerProfile, Headcount
from ccnl_engine.inputs import WorkerCategory
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from decimal import Decimal

    from ccnl_engine.event.types import WorkEvent
    from ccnl_engine.period.results import PeriodResult

__all__ = ["METAL_CRAFTS", "crafts_run", "posted"]

METAL_CRAFTS = "metalmeccanico-artigianato"


def crafts_run(
    *events: WorkEvent,
    sector: str | None = "metalmeccanica",
    level: str = "4",
    category: WorkerCategory | None = WorkerCategory.OPERAIO,
    month: int = 3,
    **fields: Any,  # noqa: ANN401
) -> PeriodResult:
    """Return a run of a crafts firm of ten workers, hired on 1 January 2020.

    ``fields`` replaces fields of the ``Employment``.

    Returns:
        The regular run of ``month``, March 2026 by default.
    """
    return commercio_run(
        *events,
        month=month,
        employer=EmployerProfile(headcount=Headcount(10), subsector=sector),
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
