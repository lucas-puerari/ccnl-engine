"""The short-contract bands and caps, the disability and the therapy of a comporto.

Chimica art. 40 B-C (text of 2006) and art. 31 B (renewal of 2025):

- "Nel caso di contratti di lavoro di durata prevista fino a tre anni e di
  apprendistato" the comporto is 60, 90, 120 or 150 days and the pay 30,
  45, 60 or 75 days in full and as many at half
  (:attr:`~italian_payroll_engine.sickness.integration.cumulation.models.SicknessCumulation.term_bands`);
- "Per i lavoratori con disabilità certificata ai sensi della Legge n.
  68/1999, i termini di conservazione del posto [...] sono estesi di un
  ulteriore 30%" (``disabled_comporto_increase``);
- the therapy days of oncological and degenerative illnesses are left out
  of the comporto "fino ad un massimo di un periodo pari al 100% del
  periodo di comporto spettante" (``therapy_cap_share``).

Ceramica art. 37 keeps the pay of those days out: the 50% periods "sono
prolungati di un ulteriore numero di giornate pari a quelle di ricovero
ospedaliero (fino ad un massimo di 60 giorni)" (``therapy_unpaid``).
"""

from __future__ import annotations

import math
from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.sickness.cumulation.events import rules as events
from italian_payroll_engine.sickness.cumulation.exclusions.rules import (
    excluded_days,
    therapy_in_full,
)
from italian_payroll_engine.sickness.cumulation.limits import rules as lim
from italian_payroll_engine.sickness.cumulation.vertical.rules import proportional_limit
from italian_payroll_engine.sickness.history.models import relapse_chain
from italian_payroll_engine.sickness.window.rules import months_after, window_start

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.sickness.cumulation.rules import (
        CcnlDay,
        CumulativeTreatment,
    )
    from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
    from italian_payroll_engine.sickness.integration.band.models import (
        SicknessSeniorityBand,
    )
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )
    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = [
    "band_of",
    "calendar_band",
    "capped",
    "disabled_limit",
    "therapy_day",
    "therapy_left_out",
]


def band_of(
    cumulation: SicknessCumulation, worker: SicknessWorker, months: int
) -> SicknessSeniorityBand:
    """Return the band of the worker: by the contract's length, else seniority.

    Returns:
        The shortest term band holding the planned length of a fixed-term
        or apprenticeship contract; else the band of ``months`` of
        seniority (a contract longer than every term band, or a permanent
        one).

    Raises:
        MissingRequiredFactError: When the CCNL has term bands and the
            length of such a contract is not stated.
    """
    bands = cumulation.term_bands
    if not bands or not (worker.fixed_term or worker.apprentice):
        return cumulation.band_of(months)
    length = worker.contract_months
    if length is None:
        msg = (
            "the CCNL scales the sick pay and the comporto of a fixed-term or "
            "apprenticeship contract by its planned length: state "
            "FixedTerm.planned_months or Apprentice.programme_months"
        )
        raise MissingRequiredFactError(
            msg,
            feature="sickness",
            remediation="State the planned length of the contract in months.",
        )
    held = [b for b in bands if length <= b.term_months_until]
    return held[0] if held else cumulation.band_of(months)


def _counts_from(
    cumulation: SicknessCumulation, episode: SicknessEpisode, first: date
) -> bool:
    """Return whether the counts hold a day of ``episode`` from ``first`` on.

    Returns:
        ``False`` for an illness whose days the CCNL all leaves out
        (Autoscuole art. 23 A c. 8, tuberculosis).
    """
    days = (episode.ended_on - max(first, episode.started_on)).days + 1
    return days > excluded_days(
        (episode,),
        first,
        episode.ended_on,
        hospital=cumulation.hospital_excluded_from_counts,
        other=cumulation.excluded_from_counts,
    )


def calendar_band(
    treatment: CumulativeTreatment, band: SicknessSeniorityBand
) -> SicknessSeniorityBand:
    """Return ``band`` with the days of its months for a single illness.

    Returns:
        ``band`` counted by the calendar from the first day of the illness;
        ``band`` itself without months, or when another illness has a sick
        day the counts hold in the window that ends on the first day of the
        episode.
    """
    if band.full_pay_months is None:
        return band
    start, earlier = treatment.episode.started_on, treatment.earlier
    first = window_start(start, 0, band.window_months or 0)
    illness = relapse_chain(treatment.episode, earlier)
    others = [e for e in earlier if e not in illness and e.ended_on >= first]
    if any(_counts_from(treatment.cumulation, e, first) for e in others):
        return band
    return band.by_calendar(illness[-1].started_on)


def rounded_pay_band(
    treatment: CumulativeTreatment, band: SicknessSeniorityBand
) -> SicknessSeniorityBand:
    """Apply rounded monthly pay banks to an eligible fixed term.

    Returns:
        The adjusted band, or the original band without a known eligible term.
    """
    rule, worker = treatment.cumulation.fixed_term_rounded_pay, treatment.worker
    if worker.fixed_term and rule is not None:
        months = rule.months(worker)
        if months is not None:
            return rule.band(band, months)
    return band


def disabled_limit(
    cumulation: SicknessCumulation, disabled: bool | None, limit: int
) -> int:
    """Return the comporto ``limit`` of a worker with a certified disability.

    Returns:
        ``limit`` times one plus ``disabled_comporto_increase``, rounded up,
        when ``disabled`` is true; else ``limit``.
    """
    share = cumulation.disabled_comporto_increase
    if share is None or disabled is not True:
        return limit
    return math.ceil(limit * (1 + share))


def therapy_left_out(cumulation: SicknessCumulation, days: int, limit: int) -> int:
    """Return the therapy ``days`` the comporto leaves out, within the cap.

    Returns:
        ``days``, at most ``therapy_cap_share`` of the comporto ``limit``
        rounded down, when the CCNL caps them.
    """
    share = cumulation.therapy_cap_share
    if share is None:
        return days
    return min(days, int(limit * share))


def therapy_day(
    treatment: CumulativeTreatment, day: date, ccnl_day: CcnlDay
) -> CcnlDay:
    """Return ``ccnl_day``, in full or unpaid by the clause on the therapies.

    The pay runs for the comporto's days of the treatment chain, plus the
    hospital days of the chain the comporto leaves out: the days the therapy
    days add to the comporto keep the job, not the pay.  A chain that starts
    anew is paid anew within that comporto.

    Returns:
        ``ccnl_day`` at no rate when the CCNL leaves those days unpaid
        (``therapy_unpaid``) and ``day`` is within the comporto but past
        that pay; a day in full, within the comporto, for a therapy day the
        CCNL pays so; ``ccnl_day`` otherwise.
    """
    cumulation = treatment.cumulation
    if therapy_in_full(cumulation.excluded_from_counts, treatment.episode, day):
        return replace(
            ccnl_day,
            beyond_comporto=False,
            rate=Decimal(1),
            carenza_rate=Decimal(1),
            uncovered_only=False,
        )
    if not cumulation.therapy_unpaid or ccnl_day.beyond_comporto:
        return ccnl_day
    stays = events.hospital_left_out(
        cumulation,
        [*treatment.earlier, treatment.episode],
        treatment.chain[1],
        day,
        serious=treatment.special_eligible(),
        days=lim.counter(cumulation, treatment.worker),
    )
    if treatment.chain_days(day) - stays <= treatment.comporto_limit():
        return ccnl_day
    return replace(ccnl_day, rate=Decimal(0), carenza_rate=Decimal(0))


def capped(cumulation: SicknessCumulation, worker: SicknessWorker, limit: int) -> int:
    """Return the comporto ``limit`` under the caps of the worker's contract.

    Returns:
        At most the cap of a fixed-term contract, or the comporto of the
        programme for an apprentice.
    """
    limit = proportional_limit(cumulation, worker, limit)
    if worker.fixed_term:
        limit = min(limit, _fixed_term_cap(cumulation, worker) or limit)
    limits = cumulation.chain_limits
    if limits is None or not worker.apprentice:
        return limit
    days = limits.apprentice_days(worker.programme_months)
    return limit if days is None else min(limit, days)


def _fixed_term_cap(
    cumulation: SicknessCumulation, worker: SicknessWorker
) -> int | None:
    """Return the most days a fixed-term contract keeps the job.

    Returns:
        ``SicknessCumulation.fixed_term_cap``; for a part of the contract and
        counts in working days, that part of its working days.
    """
    months, hired = worker.contract_months, worker.hired_on
    rule = cumulation.fixed_term_paid_period
    if rule is not None and rule.term_caps_protection:
        return worker.contract_days()
    days = cumulation.fixed_term_cap(months)
    share = cumulation.fixed_term_comporto_share
    if share is None or months is None or hired is None or not cumulation.working_days:
        return days
    end = months_after(hired, share.counted(months)) - timedelta(days=1)
    return share.part(lim.counter(cumulation, worker)(hired, end))
