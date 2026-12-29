"""The sick days INPS pays an operaio agricolo a tempo determinato.

INPS, Guida alla tutela previdenziale della malattia (September 2024, p.
4): "51 giornate di iscrizione negli elenchi nominativi dell'anno
precedente oppure 51 giornate di iscrizione nell'anno in corso, purché
prima dell'inizio dell'evento di malattia"; "l'indennità è riconosciuta per
un numero di giorni pari a quelli di iscrizione negli elenchi, con un
massimo di 180 giorni nell'anno solare"; "se le 51 giornate sono state
lavorate nell'anno in corso, il numero massimo di giornate indennizzabili è
30".  The days counted are every day of sickness, the unpaid ones too (circ.
157/1984 point 2.4: "sono comprese [...] anche le giornate per le quali
l'indennita' non e' stata corrisposta").  A sickness that goes on into the
next year has the days of registration of the year it started in, when they
are 51 or more (same point, notes 26 and 27).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.sickness.agricultural.inputs import AgriculturalDays
    from italian_payroll_engine.sickness.indemnity.models import InpsSickPayRates

__all__ = ["AgriculturalLimit", "agricultural_limit"]

_REQUIRED = 51
_CURRENT_YEAR_DAYS = 30


class _YearCounts(Protocol):
    short_term: dict[int, int]


@dataclass(frozen=True)
class AgriculturalLimit:
    """The indemnified days of a calendar year, INPS paying them directly.

    Attributes:
        days: Days of the calendar year of the illness INPS pays at most.
        started_in: That year.
        next_days: Days of the year after, when the illness goes on.
        carenza_days: Days of the waiting period, counted but not paid.
        direct_after: Episode day after which INPS pays directly: every one.
    """

    days: int
    started_in: int
    next_days: int
    carenza_days: int
    direct_after: int = 0

    def allows(self, index: int, day: date, inps: _YearCounts) -> bool:
        """Count ``day`` against its year.

        Returns:
            Whether the day is within the days of the year, or of the waiting
            period, which INPS does not pay.
        """
        count = inps.short_term.get(day.year, 0) + 1
        inps.short_term[day.year] = count
        limit = self.days if day.year == self.started_in else self.next_days
        return index <= self.carenza_days or count <= limit


def agricultural_limit(
    days: AgriculturalDays | None, inps: InpsSickPayRates, started_in: int
) -> AgriculturalLimit | None:
    """Return the days a year INPS pays from the registration days.

    Args:
        days: The days of registration stated.
        inps: The INPS rules.
        started_in: Year of the first day of the illness.

    Returns:
        The registration days of the year before, at most the INPS annual
        maximum, when they are 51 or more; else 30 when the current year
        has 51; else none; ``None`` when the days are not stated.
    """
    if days is None:
        return None
    if days.previous_year >= _REQUIRED:
        paid = min(days.previous_year, inps.annual_max_days)
    elif days.current_year >= _REQUIRED:
        paid = _CURRENT_YEAR_DAYS
    else:
        paid = 0
    current = days.current_year if days.current_year >= _REQUIRED else 0
    return AgriculturalLimit(
        paid, started_in, min(current, inps.annual_max_days), inps.carenza_days
    )
