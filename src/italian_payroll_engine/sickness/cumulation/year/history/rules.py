"""Whether sick days before the recorded history could change the count.

The days before
:attr:`~italian_payroll_engine.sickness.cumulation.worker.models.SicknessWorker.
known_from` are asked only when they matter.  Over a window of days counted
back (Commercio art. 190: 180 days "in un anno solare", 365 days) they matter
when the days recorded and every unrecorded day of the employment in the window
together pass the comporto.  A count from 1 January and a window that leaves
days out keep the plain test: any day not recorded.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.cumulation.year.vertical.rules import (
    vertical_beyond,
    year_start,
)

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.comporto.models import ComportoWindow
    from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment

__all__ = ["history_reach"]


def _leaves_days_out(treatment: YearTreatment, window: ComportoWindow) -> bool:
    return bool(
        window.window_days is None
        or window.hospital_excluded
        or window.exclusions
        or treatment.rules.excluded_treatment_days
    )


def _window_reach(treatment: YearTreatment, known: date, hired: date) -> bool:
    window = treatment.window
    if window is None:
        return False
    if _leaves_days_out(treatment, window):
        return known > max(hired, window.first_day(treatment.episode.started_on))
    last = treatment.episode.ended_on
    unknown = (known - max(hired, window.first_day(last))).days
    most = min(treatment.limit, treatment.limit_of(window))
    return unknown > 0 and treatment.window_days(window, last) + unknown > most


def history_reach(treatment: YearTreatment) -> bool:
    """Return whether sick days before the known history could change the count.

    Returns:
        ``False`` when the history is complete, or complete from the first day
        of the employment; else whether the unrecorded days could pass the
        comporto of the window or of a vertical part time, or fall in a year
        the CCNL counts from 1 January.
    """
    known, start = treatment.worker.known_from, treatment.episode.started_on
    hired = treatment.worker.hired_on or date.min
    if known is None or known <= hired:
        return False
    if treatment.rules.counts_the_year and known > date(start.year, 1, 1):
        return True
    last = treatment.episode.ended_on
    vertical = vertical_beyond(treatment, last, known)
    if vertical is not None:
        return vertical and known > max(hired, year_start(last))
    return _window_reach(treatment, known, hired)
