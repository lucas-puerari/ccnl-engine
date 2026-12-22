"""The insured absences whose days accrue no ferie and no extra months.

An extraordinary leave accrues no leave, 13th or TFR (art. 42 c. 5-quinquies
D.Lgs. 151/2001).  A recall to arms counts for the seniority steps, the
notice and the TFR alone (Commercio art. 182: "ai soli effetti
dell'indennità di anzianità [...] nonché degli scatti di anzianità e del
preavviso"), so its days accrue neither the ferie nor the extra months.  Nor
does a parental leave the CCNL leaves unpaid (lavoro domestico art. 25 c. 7:
"senza maturazione di alcun istituto retributivo diretto e indiretto").
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.extraordinary.inputs import ExtraordinaryLeaveEvent
from ccnl_engine.absence.insured.parental.inputs import ParentalLeaveEvent
from ccnl_engine.absence.insured.recall.inputs import MilitaryRecallEvent

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ccnl_engine.agreement.facade import CCNL

__all__ = ["unaccrued_days"]


def unaccrued_days(
    events: Iterable[object], ccnl: CCNL | None = None
) -> frozenset[date]:
    """Return the calendar days of the leaves of ``events`` that accrue nothing.

    Returns:
        Every day of an extraordinary leave, of a recall to arms and of a
        parental leave ``ccnl`` leaves unpaid.
    """
    work = None if ccnl is None else ccnl.work_rules
    insured = None if work is None else work.insured_absence
    unpaid = insured is not None and insured.parental_unpaid is not None
    return frozenset(
        event.started_on + timedelta(days=i)
        for event in events
        if isinstance(event, ExtraordinaryLeaveEvent | MilitaryRecallEvent)
        or (unpaid and isinstance(event, ParentalLeaveEvent))
        for i in range((event.ended_on - event.started_on).days + 1)
    )
