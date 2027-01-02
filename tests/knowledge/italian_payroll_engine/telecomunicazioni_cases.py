"""Full payroll runs for the Telecomunicazioni (Asstel) text cases.

Level C1 from January to November 2026 (Allegato 1, tabella b, PDF p. 154):
1,948.73 of minimo, ex contingenza and EDR and 40.00 of sector element,
1,988.73 a month: 11.4956 an hour over 173 and 76.49 a day over 26 (art. 40).
The premiums of art. 30 are on 1,948.73 over 173, 11.2644 an hour.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.inputs import EmploymentPeriod

__all__ = ["CCNL", "amount", "cents", "events_pay", "run_tlc"]

CCNL = "telecomunicazioni-asstel"


def run_tlc(
    month: int = 3,
    *,
    kind: str = "regular",
    level: str = "C1",
    hired: date = date(2025, 1, 1),
    ended: date | None = None,
    period: EmploymentPeriod | None = None,
    events: tuple[WorkEvent, ...] = (),
    employment: dict[str, Any] | None = None,
    employer: dict[str, Any] | None = None,
    opening: PeriodState | None = None,
) -> PeriodResult:
    """Calculate a 2026 run of a full-time impiegato, a quadro at level D1.

    Returns:
        The payroll result for the specified month and events.
    """
    category = (
        WorkerCategory.QUADRO if level.endswith("D1") else WorkerCategory.IMPIEGATO
    )
    worker = {"level_code": level, "category": category, **(employment or {})}
    return run(
        kind,
        month,
        ccnl=CCNL,
        hired=hired,
        ended=ended,
        period=period,
        events=events,
        employment=worker,
        employer=employer,
        opening=opening,
    )


def events_pay(result: PeriodResult) -> list[str]:
    """Return the amounts of the pay items of the events, in order.

    Returns:
        One amount for each item posted by an event.
    """
    return [str(i.amount) for i in result.pay_items if "_evt" in i.item_id]


def cents(result: PeriodResult, *items: str) -> dict[str, str]:
    """Return the amounts of the pay items named, ``"0.00"`` for one not there.

    Returns:
        The amounts by the name asked for, without the period of the item id.
    """
    found = {
        i.item_id.split("_2026-")[0]: str(i.amount)
        for i in result.pay_items
        if "_evt" not in i.item_id
    }
    return {name: found.get(name, "0.00") for name in items}
