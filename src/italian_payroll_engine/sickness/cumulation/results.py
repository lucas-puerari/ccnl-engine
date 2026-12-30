"""What the cumulated sick pay of the days a run pays rests on.

The treatment of :mod:`~italian_payroll_engine.sickness.cumulation.rules` reads
the episodes the state records.  It is certain only when nothing the engine
does not know could change it:

- the seniority: without it the first band applies, which is the treatment
  of every band until the counts pass the full-pay or comporto days of the
  first band;
- the history: with the recorded episodes complete only from
  :attr:`~italian_payroll_engine.sickness.cumulation.rules.SicknessWorker.known_from`,
  as many sick days as the calendar days before it (within the window and
  the employment) could add to the comporto, to a chain that could reach
  back past it, and to the short absences of the year;
- the exemption of a short absence, when its rank could reduce it.

The counts never decrease within an episode, so the last day paid holds the
highest.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.cumulation.extended.rules import (
    disability_unknown,
    disability_unpaid,
)
from italian_payroll_engine.sickness.cumulation.limits import rules as lim
from italian_payroll_engine.sickness.cumulation.term import rules as term

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
    from italian_payroll_engine.sickness.integration.band.models import (
        SicknessSeniorityBand,
    )

__all__ = ["CumulationReport", "cumulation_report"]


@dataclass(frozen=True)
class CumulationReport:
    """What the treatment of the days a run pays rests on.

    Attributes:
        band: Seniority band applied.
        chain_days: Days of the treatment chain on the last day paid.
        window_days: Sick days within the window on the last day paid.
        reduced: Whether a day paid within the comporto is past the
            full-pay days of the band.
        seniority_reach: Whether the seniority is unknown and a band with
            more days could change the treatment.
        band_changes: Whether the band changes within the days paid.
        history_reach: Whether sick days before the recorded history could
            change the treatment.
        exemption_reach: Whether an unstated short-absence exemption could
            change the treatment.
        disability_reach: Whether an unstated disability could keep a day
            paid within the comporto.
        disability_unpaid: Whether a disability keeps a day within the
            comporto without pay.
        stays_reach: Whether the days pass the comporto and the stays of an
            illness counted in it are not stated.
    """

    band: SicknessSeniorityBand
    chain_days: int
    window_days: int
    reduced: bool
    seniority_reach: bool
    band_changes: bool
    history_reach: bool
    exemption_reach: bool
    disability_reach: bool = False
    disability_unpaid: bool = False
    stays_reach: bool = False


def _stays_reach(treatment: CumulativeTreatment, last: date) -> bool:
    """Return whether stays not stated could keep ``last`` in the comporto.

    Returns:
        Whether ``last`` is past the comporto and an illness of its window
        does not say its hospital stays.
    """
    first = treatment.window_first(last)
    counted = (*treatment.earlier, treatment.episode)
    return treatment.comporto_count(last) > treatment.comporto_limit() and any(
        e.hospital_stays is None and e.ended_on >= first for e in counted
    )


def _unknown_days(treatment: CumulativeTreatment, day: date) -> int:
    """Return the most sick days before the known history in the window.

    Returns:
        The days from the start of the window, or of the employment if
        later, to the first known day; zero when the whole history is
        known.
    """
    known = treatment.worker.known_from
    if known is None:
        return 0
    first = treatment.window_first(day)
    hired = treatment.worker.hired_on
    if hired is not None and hired > first:
        first = hired
    return max(0, (known - first).days)


def _history_reach(treatment: CumulativeTreatment, last: date) -> bool:
    """Return whether unknown sick days could change the treatment.

    Returns:
        Whether they could pass the comporto, the full-pay days of a chain
        that could reach back past the known history, or reduce a short
        absence of a year the history does not cover from its start.
    """
    unknown = _unknown_days(treatment, last)
    known = treatment.worker.known_from
    if unknown == 0 or known is None:
        return False
    cumulation, episode = treatment.cumulation, treatment.episode
    reset = cumulation.reset_after_days
    linked = reset is None or (treatment.chain[1] - known).days < reset
    short = cumulation.short_absences
    short_unknown = (
        short is not None
        and known > date(episode.started_on.year, 1, 1)
        and episode.days <= short.max_days
        and episode.short_absence_exempt is not True
    )
    return (
        treatment.comporto_count(last) + unknown > treatment.comporto_limit()
        or (
            linked and treatment.chain_days(last) + unknown > treatment.full_pay_limit()
        )
        or short_unknown
    )


def _reduced_paid(treatment: CumulativeTreatment, span: tuple[date, date]) -> bool:
    """Return whether a day of ``span`` within the comporto is reduced.

    Returns:
        Whether the first reduced day of the span, if any, is within the
        comporto.
    """
    first = max(span[0], treatment.first_reduced())
    return (
        first <= span[1]
        and treatment.comporto_count(first) <= treatment.comporto_limit()
    )


def cumulation_report(
    treatment: CumulativeTreatment, span: tuple[date, date]
) -> CumulationReport:
    """Return what the treatment of the days of ``span`` rests on.

    Returns:
        The band, the counts and what could change them.
    """
    last = span[1]
    band = treatment.band
    chain, window = treatment.chain_days(last), treatment.window_days(last)
    first_band = term.calendar_band(treatment, treatment.cumulation.bands[0])
    first_full = first_band.full_pay_days
    if first_band.serious_full_pay_days is not None and treatment.special_eligible():
        first_full = first_band.serious_full_pay_days
    first_comporto = first_band.comporto_days
    if first_band.serious_comporto_days is not None and treatment.special_eligible():
        first_comporto = first_band.serious_comporto_days
    episode, cumulation = treatment.episode, treatment.cumulation
    first_full = lim.increased(cumulation, episode, first_full)
    first_comporto = lim.increased(cumulation, episode, first_comporto)
    return CumulationReport(
        band=band,
        chain_days=chain,
        window_days=window,
        reduced=_reduced_paid(treatment, span),
        seniority_reach=treatment.worker.seniority is None
        and (chain > first_full or window > first_comporto),
        band_changes=treatment.band_on(last).seniority_months_from
        != band.seniority_months_from,
        history_reach=_history_reach(treatment, last),
        exemption_reach=treatment.short.unknown,
        disability_reach=disability_unknown(treatment, last),
        disability_unpaid=disability_unpaid(treatment, span),
        stays_reach=_stays_reach(treatment, last),
    )
