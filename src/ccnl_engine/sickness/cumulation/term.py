"""The short-contract bands, the disability and the therapy cap of a comporto.

Chimica art. 40 B-C (text of 2006) and art. 31 B (renewal of 2025):

- "Nel caso di contratti di lavoro di durata prevista fino a tre anni e di
  apprendistato" the comporto is 60, 90, 120 or 150 days and the pay 30,
  45, 60 or 75 days in full and as many at half
  (:attr:`~ccnl_engine.sickness.integration.cumulation.SicknessCumulation.term_bands`);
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
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.errors import MissingRequiredFactError
from ccnl_engine.sickness.cumulation import events
from ccnl_engine.sickness.cumulation import limits as lim

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.sickness.cumulation.rules import CcnlDay, CumulativeTreatment
    from ccnl_engine.sickness.cumulation.worker import SicknessWorker
    from ccnl_engine.sickness.integration.band.models import SicknessSeniorityBand
    from ccnl_engine.sickness.integration.cumulation import SicknessCumulation

__all__ = ["band_of", "disabled_limit", "therapy_day", "therapy_left_out"]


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
    """Return ``ccnl_day``, unpaid past the pay that only the stays prolong.

    The pay runs for the comporto's days of the treatment chain, plus the
    hospital days of the chain the comporto leaves out: the days the therapy
    days add to the comporto keep the job, not the pay.  A chain that starts
    anew is paid anew within that comporto.

    Returns:
        ``ccnl_day`` at no rate when the CCNL leaves those days unpaid
        (``therapy_unpaid``) and ``day`` is within the comporto but past
        that pay; ``ccnl_day`` otherwise.
    """
    cumulation = treatment.cumulation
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
