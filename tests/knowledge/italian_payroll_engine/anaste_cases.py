"""Runs of 2026 of an ANASTE worker of level 4 hired on 1 March 2024."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine import EmployerProfile, PayrollRun, PeriodFacts
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

__all__ = ["CCNL", "HIRED", "PART_TIME", "anaste_run"]

CCNL = "istituzioni-servizi-socio-assistenziali-anaste"
HIRED = date(2024, 3, 1)
#: Half of the 38 hours of art. 38.
PART_TIME: dict[str, object] = {
    "weekly_hours": WeeklyHours(Decimal(19)),
    "full_time_weekly_hours": WeeklyHours(Decimal(38)),
}


def anaste_run(
    *events: WorkEvent,
    level: str = "4",
    hired: date = HIRED,
    month: int = 3,
    run: PayrollRun | None = None,
    employer: EmployerProfile | None = None,
    facts: PeriodFacts | None = None,
    **worker: object,
) -> PeriodResult:
    """Return a run of 2026, the regular one of ``month`` by default.

    Returns:
        The result of the run.
    """
    fields: dict[str, object] = {
        "ccnl_id": CCNL,
        "level_code": level,
        "employment_period": EmploymentPeriod(hired),
    }
    return commercio_run(
        *events,
        month=month,
        run=run,
        employer=employer,
        facts=facts,
        **(fields | worker),
    )
