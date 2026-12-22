"""The insured absences whose days accrue no ferie and no extra months.

An extraordinary leave accrues no leave, 13th or TFR (art. 42 c. 5-quinquies
D.Lgs. 151/2001).  A recall to arms counts for the seniority steps, the
notice and the TFR alone (Commercio art. 182: "ai soli effetti
dell'indennità di anzianità [...] nonché degli scatti di anzianità e del
preavviso"), so its days accrue neither the ferie nor the extra months.
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.extraordinary.inputs import ExtraordinaryLeaveEvent
from ccnl_engine.absence.insured.recall.inputs import MilitaryRecallEvent

if TYPE_CHECKING:
    from collections.abc import Iterable

__all__ = ["unaccrued_days"]


def unaccrued_days(events: Iterable[object]) -> frozenset[date]:
    """Return the calendar days of the leaves of ``events`` that accrue nothing.

    Returns:
        Every day of an extraordinary leave and of a recall to arms.
    """
    return frozenset(
        event.started_on + timedelta(days=i)
        for event in events
        if isinstance(event, ExtraordinaryLeaveEvent | MilitaryRecallEvent)
        for i in range((event.ended_on - event.started_on).days + 1)
    )
