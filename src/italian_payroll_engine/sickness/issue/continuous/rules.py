"""Notice on an illness without a break past the days the job is kept for.

FISM art. 69 b) 1: "mantenimento del posto di lavoro per assenza continuativa
fino ad un massimo di 180 giorni", beside the days summed over three years.
The pay has a measure of its own, so no amount changes.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.sickness.history.models import unbroken_since

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.pay.handlers import EpisodePay
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

__all__ = ["CONTINUOUS_PASSED", "continuous_issues"]

#: The absence goes on past the continuous days the job is kept for.
CONTINUOUS_PASSED = "sickness_continuous_comporto_passed"


def continuous_issues(
    episode: SicknessEpisode, pay: EpisodePay, terms: SicknessTerms
) -> tuple[CalculationIssue, ...]:
    """Return the notice of an absence past ``continuous_comporto_days``.

    Returns:
        The notice when the days from the start of the unbroken absence to the
        last one paid, less the therapy days the episode states, are more than
        the CCNL keeps the job for; nothing without the clause.
    """
    limit = None if terms.rules is None else terms.rules.ccnl.continuous_comporto_days
    if limit is None or not pay.segments:
        return ()
    since, last = unbroken_since(episode, terms.history), pay.segments[-1].last
    left_out = sum(day <= last for day in episode.excluded_comporto_days or ())
    days = (last - since).days + 1 - left_out
    if days <= limit:
        return ()
    return (
        CalculationIssue(
            code=CONTINUOUS_PASSED,
            message=(
                f"sickness episode '{episode.episode_id}': absent without a break "
                f"since {since}, {days} days counted, and the CCNL keeps the job "
                f"for {limit}: the employer may end the employment (art. 2110 c. 2 "
                "c.c.); the sick pay does not change"
            ),
            status=CalculationStatus.PROVISIONAL,
            source=terms.source,
            capability="sickness",
            cause=IssueCause.CONDITION,
            blocks=False,
        ),
    )
