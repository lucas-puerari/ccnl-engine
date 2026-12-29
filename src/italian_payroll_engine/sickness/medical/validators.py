"""Prevent a whole-day medical visit from also being paid as another absence."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.medical.inputs import MedicalVisitEvent
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent


def check_medical_visit_overlap(events: tuple[WorkEvent, ...]) -> None:
    """Reject double payment or deduction of a whole-day visit.

    Raises:
        InvalidInputError: When a full-day visit shares its day with a
            sickness episode, unpaid absence or another full-day visit.
    """
    visits = [e for e in events if isinstance(e, MedicalVisitEvent)]
    for visit in visits:
        if visit.hours is not None:
            continue
        day = visit.event_date
        other = sum(e.event_date == day for e in visits)
        episode = any(
            e.started_on <= day <= e.ended_on
            for e in events
            if isinstance(e, SicknessEpisode)
        )
        absence = any(
            e.event_date <= day <= (e.end_date or e.event_date)
            for e in events
            if isinstance(e, AbsenceEvent)
        )
        if other > 1 or episode or absence:
            msg = f"A whole-day medical visit on {day} overlaps another absence"
            raise InvalidInputError(msg, field="MedicalVisitEvent.event_date")
