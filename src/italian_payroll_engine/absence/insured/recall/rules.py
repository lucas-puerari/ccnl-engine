"""Who pays the indemnity of a recall, and the days the employer pays nothing.

INPS pays the indemnity directly to the categories the CCNL rule names (the
impiegati of the commerce: INPS service page on the indemnity, updated 31
January 2025); a quadro takes the rules of the impiegati (L. 190/1985 art.
2 c. 3: "ai lavoratori di cui al comma 1 si applicano le norme riguardanti
la categoria degli impiegati").  On those days the employer owes no pay at
all, so they leave the days of the art. 13 TUIR deductions, as an unpaid
absence with ``no_pay_due`` does.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.insured.recall.inputs import MilitaryRecallEvent
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.extra_month.days.rules import absence_days

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL

__all__ = ["paid_directly", "unpaid_days"]


def paid_directly(category: WorkerCategory, direct: tuple[WorkerCategory, ...]) -> bool:
    """Return whether INPS pays the indemnity of ``category`` directly.

    Returns:
        Whether ``category``, or the impiegati for a quadro, is in ``direct``.
    """
    return category in direct or (
        category is WorkerCategory.QUADRO and WorkerCategory.IMPIEGATO in direct
    )


def unpaid_days(
    events: Iterable[object], ccnl: CCNL, category: WorkerCategory | None
) -> list[date]:
    """Return the days of ``events`` for which the employer owes no pay.

    Returns:
        The days of the unpaid absences with ``no_pay_due`` and of the
        recalls whose indemnity INPS pays directly.
    """
    work = ccnl.work_rules
    insured = None if work is None else work.insured_absence
    rules = None if insured is None else insured.military_recall
    direct = (
        rules is not None
        and category is not None
        and paid_directly(category, rules.inps_pays_directly)
    )
    days: list[date] = []
    for event in events:
        if isinstance(event, AbsenceEvent) and event.no_pay_due:
            days.extend(event.days)
        elif isinstance(event, MilitaryRecallEvent) and direct:
            days.extend(sorted(absence_days(event.started_on, event.ended_on)))
    return days
