"""Whether an unstated periodo di prova can still cover an illness.

D.Lgs. 104/2022 art. 7 c. 1: the probation "non può essere superiore a sei
mesi, salva la durata inferiore prevista dalle disposizioni dei contratti
collettivi"; c. 3: "In caso di sopravvenienza di eventi, quali malattia,
infortunio, congedo di maternità o paternità obbligatori, il periodo di prova
è prolungato in misura corrispondente alla durata dell'assenza".  Art. 16 c. 1
applies it to the employments already in place on 1 August 2022 too.

Limits: art. 1 c. 4 lett. d) leaves out the relatives who live with the
employer, which no input states.  A change of contractor counts from the new
hire, also where the CCNL excludes a new probation (Multiservizi art. 4).
"""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from enum import Enum
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.window.rules import months_after

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = ["Probation", "probation_at", "within_longest"]

#: Longest probation in months, art. 7 c. 1 of D.Lgs. 104/2022.
_LONGEST_MONTHS = 6
#: Months from the hire after which an extension the run does not know
#: (injury, maternity, a sickness of another provider) is no longer reported.
#: A choice of this engine, NOT a limit of the law: a worker absent more than
#: six months in the probation could still be in it.  The treatment is paid
#: meanwhile, so the error is in favour of the worker.
_REPORTED_MONTHS = 12
#: Weekly hours up to which the decree does not apply, art. 1 c. 4 lett. b).
_EXCLUDED_WEEKLY_HOURS = Decimal(3)


class Probation(Enum):
    """What the hire date says of a probation whose end is not stated.

    Attributes:
        POSSIBLE: The day can be in the probation.
        IF_EXTENDED: Only an absence the run does not know can put it there.
        OVER: The day is taken as past the probation.
    """

    POSSIBLE = "possible"
    IF_EXTENDED = "if_extended"
    OVER = "over"


def within_longest(hired: date, day: date) -> bool:
    """Return whether ``day`` is within the longest probation from the hire.

    Returns:
        ``True`` before the same day six months after ``hired``.
    """
    return day < months_after(hired, _LONGEST_MONTHS)


def _last_day(
    hired: date, day: date, episodes: Iterable[SicknessEpisode], limit: date | None
) -> date:
    """Return the last day of the longest probation, as known on ``day``.

    Returns:
        The day before the same day six months after the hire, moved on by
        each sick day of ``episodes`` before ``day`` and within it.
    """
    last = (limit or months_after(hired, _LONGEST_MONTHS)) - timedelta(days=1)
    sick = {e.started_on + timedelta(days=n) for e in episodes for n in range(e.days)}
    for absent in sorted(d for d in sick if hired <= d < day):
        if absent > last:
            break
        last += timedelta(days=1)
    return last


def probation_at(
    worker: SicknessWorker, day: date, episodes: Iterable[SicknessEpisode]
) -> Probation:
    """Return whether ``day`` can fall in a probation not stated.

    Args:
        worker: The facts of the worker, the hire among them.
        day: First day of the illness.
        episodes: The sickness the run knows, which extends the probation.

    Returns:
        :attr:`Probation.POSSIBLE` without the hire date, and for a week the
        decree leaves out.
    """
    hours = worker.weekly_hours
    outside = hours is not None and hours <= _EXCLUDED_WEEKLY_HOURS
    if worker.hired_on is None or outside:
        return Probation.POSSIBLE
    if day <= _last_day(worker.hired_on, day, episodes, worker.probation_limit_on):
        return Probation.POSSIBLE
    if day < months_after(worker.hired_on, _REPORTED_MONTHS):
        return Probation.IF_EXTENDED
    return Probation.OVER
