"""Full payroll runs for the local public transport text cases, 2026 and 2027.

Parametro 175 from August 2026 (intesa of 11 December 2024): tabellare,
contingenza and TDR 1,965.57, a scatto 26.85, EDR 2024 40.00.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine import PeriodFacts
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

CCNL = "autoferrotranvieri-internavigatori"


def run(
    *events: WorkEvent,
    level: str = "175",
    category: WorkerCategory | None = WorkerCategory.OPERAIO,
    month: int = 9,
    period: EmploymentPeriod | None = None,
    facts: PeriodFacts | None = None,
    employer: EmployerProfile | None = None,
    **worker: object,
) -> PeriodResult:
    """Calculate a month of 2026 of a worker hired on 1 January 2020.

    By September 2026 the seniority is 80 months: three scatti.

    Returns:
        The payroll result of the month.
    """
    return commercio_run(
        *events,
        month=month,
        ccnl_id=CCNL,
        level_code=level,
        category=category,
        employment_period=period or EmploymentPeriod(date(2020, 1, 1)),
        employer=employer or EmployerProfile(headcount=Headcount(80)),
        facts=facts,
        **worker,  # type: ignore[arg-type]
    )


def paid(result: PeriodResult, part: str) -> list[Decimal]:
    """Read the amounts of the pay items whose id holds ``part``.

    Returns:
        The amounts, in the order of the payslip.
    """
    return [i.amount for i in result.pay_items if part in i.item_id]
