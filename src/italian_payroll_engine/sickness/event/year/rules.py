"""The rate of a sick day by its number in the calendar year.

ANASTE art. 62 (CCNL of 9 October 2026, PDF p. 60): c. 1 pays 90% "per i primi
20 giorni complessivi di assenza per malattia" of the calendar year and 100%
from the 21st, c. 2 on "tutti i giorni", exempt cases too; c. 3 pays the first
three days of each illness up to 21 a year; cc. 6 and 7 pay in full, outside
the 21, the "ricovero ospedaliero, comprensivo dei conseguenti giorni di
prognosi, day hospital, patologie gravi che comportino terapie salvavita,
nonché cure oncologiche".
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.history.models import relapse_chain

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
    from italian_payroll_engine.sickness.event.year.models import YearBandPay
    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = ["band_rate"]

_ZERO, _WHOLE = Decimal(0), Decimal(1)
#: "Per i primi tre giorni di ciascun evento morboso".
_WAITING = 3


def _exempt(episode: SicknessEpisode, day: date) -> bool:
    """Return whether ``day`` is of a case the clause pays in full.

    Returns:
        ``True`` for a serious illness or a case stated exempt, for a stated
        day of treatment, and from the first day of a hospital stay to the
        end of the illness.
    """
    if episode.serious_illness or episode.short_absence_exempt:
        return True
    return day in (episode.excluded_comporto_days or ()) or any(
        start <= day for start, _ in episode.hospital_stays or ()
    )


def _waiting_days(treatment: YearTreatment, day: date) -> int:
    """Return the waiting days of the year up to ``day``, the exempt ones out.

    Returns:
        The first three days of each illness; a relapse has only those that
        the illness it continues left.
    """
    count = 0
    for episode in (*treatment.earlier, treatment.episode):
        chain = relapse_chain(episode, treatment.earlier)
        left = _WAITING - sum(e.days for e in chain[1:])
        for step in range(left):
            on = episode.started_on + timedelta(days=step)
            due = date(day.year, 1, 1) <= on <= min(day, episode.ended_on)
            count += due and not _exempt(episode, on)
    return count


def band_rate(
    treatment: YearTreatment, pay: YearBandPay, index: int, day: date
) -> Decimal:
    """Return the rate of ``day``, the ``index``-th of its illness.

    Returns:
        The rate of the day of the year; zero on a waiting day past those of
        the year and on a later day INPS does not pay.
    """
    exempt, number = _exempt(treatment.episode, day), treatment.year_days(day)
    if index > _WAITING:
        if number > pay.year_days:
            return _ZERO
    elif not exempt and _waiting_days(treatment, day) > pay.waiting_days:
        return _ZERO
    return _WHOLE if exempt or number > pay.first_days else pay.first_rate
