"""The days of a hospital stay INPS pays at two fifths.

INPS, "Indennità di malattia e visite mediche di controllo": the indemnity is
paid "ai 2/5 durante tutto il periodo di degenza ospedaliera, escluso il giorno
delle dimissioni per il quale viene applicata la misura intera [...] per i
ricoverati senza familiari a carico".
"""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.day.rules import SickDaySegment
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.pay.handlers import EpisodePay

__all__ = [
    "DEPENDANTS_UNKNOWN",
    "before_reduction",
    "dependants_issue",
    "in_hospital",
    "paid_share",
]

#: INPS pays days of a hospital stay and the dependants are not stated.
DEPENDANTS_UNKNOWN = "sickness_dependants_unknown"

_ONE = Decimal(1)


def in_hospital(episode: SicknessEpisode, day: date) -> bool:
    """Return whether ``day`` is in a hospital stay, its discharge excluded.

    A stay that reaches the last day known of a longer certificate is not
    over: that day is no discharge.

    Returns:
        ``True`` on a day of a stay before its last, and on its last when the
        episode goes on past the days known with the worker in hospital.
    """
    until = episode.certified_until
    goes_on = until is not None and until > episode.ended_on
    return any(
        first <= day < last or (day == last == episode.ended_on and goes_on)
        for first, last in episode.hospital_stays or ()
    )


def paid_share(rules: SickPayRules, episode: SicknessEpisode, day: date) -> Decimal:
    """Return the fraction of the ordinary indemnity INPS pays on ``day``.

    Returns:
        The reduced share in the hospital stay of a worker stated without
        dependants, whose illness INPS has not denied; else one.
    """
    reduction = rules.inps.hospital
    if reduction is None or rules.inps_denied or episode.has_dependants is not False:
        return _ONE
    return reduction.share if in_hospital(episode, day) else _ONE


def before_reduction(segment: SickDaySegment) -> SickDaySegment:
    """Return ``segment`` as if INPS paid the ordinary indemnity.

    Turismo art. 228 c. 4: "se l'indennità stessa è riconosciuta dall'INPS in
    misura ridotta, il datore di lavoro non è tenuto ad integrare la parte di
    indennità non corrisposta dall'Istituto": the integration is the one owed
    on the whole indemnity.

    Returns:
        ``segment`` with the share neither pays given back to both rates.
    """
    return replace(
        segment,
        inps_rate=segment.inps_rate + segment.lost,
        worker_rate=segment.worker_rate + segment.lost,
    )


def dependants_issue(
    episode: SicknessEpisode, pay: EpisodePay, rules: SickPayRules
) -> tuple[CalculationIssue, ...]:
    """Return the notice of a stay paid in full, the dependants not stated.

    Returns:
        A provisional, non-blocking notice when INPS pays a day of a stay of
        the run and ``SicknessEpisode.has_dependants`` is not stated.
    """
    if rules.inps.hospital is None or episode.has_dependants is not None:
        return ()
    paid = any(
        in_hospital(episode, segment.first + timedelta(days=step))
        for segment in pay.segments
        if segment.inps_rate
        for step in range((segment.last - segment.first).days + 1)
    )
    if not paid:
        return ()
    return (
        CalculationIssue(
            code=DEPENDANTS_UNKNOWN,
            message=(
                f"sickness episode '{episode.episode_id}': INPS pays two fifths "
                "of the indemnity in the hospital stay of a worker without "
                "dependants; state has_dependants, the days are paid in full "
                "meanwhile"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.FACT,
            fact="has_dependants",
            capability="sickness",
            blocks=False,
        ),
    )
