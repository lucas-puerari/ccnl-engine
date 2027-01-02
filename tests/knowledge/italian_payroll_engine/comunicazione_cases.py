"""Runs of 2026 of an artisan firm of the Area comunicazione, level 4 by default."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, TaxSector, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

__all__ = ["BOTH_FUNDS", "CCNL_ID", "NO_FUND", "artisan", "issues"]

CCNL_ID = "comunicazione-artigianato-confartigianato"
#: The funds a firm in order pays, and those of a firm that pays none.
BOTH_FUNDS = frozenset({"ebna", "sanarti"})
NO_FUND: frozenset[str] = frozenset()


def artisan(
    *events: WorkEvent,
    level: str = "4",
    month: int = 3,
    hired: date = date(2026, 1, 1),
    ended: date | None = None,
    category: WorkerCategory | None = WorkerCategory.OPERAIO,
    funds: frozenset[str] = BOTH_FUNDS,
    **worker: Any,  # noqa: ANN401
) -> PeriodResult:
    """Return a run of an artisan firm of ten employees.

    ``worker`` replaces fields of the ``Employment``.

    Returns:
        The result of the regular run of ``month``.
    """
    fields: dict[str, Any] = {
        "ccnl_id": CCNL_ID,
        "level_code": level,
        "category": category,
        "employment_period": EmploymentPeriod(hired, ended),
    } | worker
    return commercio_run(
        *events,
        month=month,
        employer=EmployerProfile(
            headcount=Headcount(10),
            inps_sector=TaxSector.ARTIGIANATO,
            contractual_funds=funds,
        ),
        **fields,
    )


def issues(result: PeriodResult) -> set[str]:
    """Return the codes of the issues of ``result``.

    Returns:
        The codes, without repetitions.
    """
    return {i.code for i in result.issues}
