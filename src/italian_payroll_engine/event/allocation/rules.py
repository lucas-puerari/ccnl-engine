"""The order the events of a run are posted in."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.month.room.rules import deduction_order
from italian_payroll_engine.sickness.medical.inputs import MedicalVisitEvent

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent

__all__ = ["processing_order"]


def processing_order(
    events: tuple[WorkEvent, ...],
    *,
    count_visits: bool = False,
    shared_injury_pool: bool = False,
) -> list[tuple[int, WorkEvent]]:
    """Return the events with their index, the absences in the order they deduct.

    The absences fill the places they hold in ``events``: the sickness, then
    the suspensions the employer pays, the leaves it does not, and the unpaid
    absences (:func:`~italian_payroll_engine.absence.month.room.rules.deduction_order`),
    each kind by its first day and the unpaid absences as given.  What a month
    counts past its pay is so always the last of it, whatever order the caller
    gave; every other event keeps its place. In a shared pool, injuries
    and sickness are processed together in date order.

    Returns:
        ``(index in events, event)`` pairs in the order they are processed.
    """
    ranks = [
        0
        if count_visits and isinstance(event, MedicalVisitEvent)
        else deduction_order(event)
        for event in events
    ]
    ranked = sorted(
        (
            (
                0 if shared_injury_pool and isinstance(e, WorkInjuryEvent) else rank,
                0 if isinstance(e, AbsenceEvent) else e.event_date.toordinal(),
                k,
            )
            for k, e in enumerate(events)
            if (rank := ranks[k]) is not None
        )
    )
    moved = (k for _, _, k in ranked)
    places = [k if rank is None else next(moved) for k, rank in enumerate(ranks)]
    return [(k, events[k]) for k in places]
