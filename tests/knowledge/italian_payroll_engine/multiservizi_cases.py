"""Payroll runs of 2026 for the two Multiservizi files, ANIP and cooperative.

Full time, permanent, an operaio of level 2 hired on 1 January 2026.  The pay
of level 2 (tables of art. 73, PDF pp. 81-82 of the text of 8 June 2021, and
of the renewal of 13 June 2025): the retribuzione base is the tabellare and
the contingenza, 513.96; the globale adds the EDR, 10.33.

- ANIP since July 2025: 779.21, base 1,293.17, globale 1,303.50;
- cooperative since July 2025: 819.21, 1,333.17, 1,343.50; since May 2026
  854.21, 1,368.17, 1,378.50; since October 2026 889.21, 1,403.17, 1,413.50.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

ANIP = "multiservizi-anip"
COOP = "multiservizi-cooperative-confapi"
HIRED = date(2026, 1, 1)
OPERAIO = WorkerCategory.OPERAIO
IMPIEGATO = WorkerCategory.IMPIEGATO
QUADRO = WorkerCategory.QUADRO


def month(
    ccnl: str,
    number: int = 3,
    level: str = "2",
    category: WorkerCategory = OPERAIO,
    *events: WorkEvent,
    kind: str = "regular",
    hired: date = HIRED,
    **worker: Any,  # noqa: ANN401 - any field of the employment
) -> PeriodResult:
    """Return the run of a month of 2026; ``worker`` replaces its facts.

    Returns:
        The payroll result.
    """
    return run(
        kind,
        number,
        ccnl=ccnl,
        hired=hired,
        events=events,
        employment={
            "level_code": level,
            "category": category,
            "roles": frozenset(),
            "full_time_week_days": 5,
            **worker,
        },
    )


def event_pay(result: PeriodResult) -> list[Decimal]:
    """Return what the first event of the run pays.

    Returns:
        The amounts of its pay items.
    """
    return [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]
