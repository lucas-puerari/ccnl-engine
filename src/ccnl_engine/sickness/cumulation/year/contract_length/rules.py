"""The carenza by event of a short fixed-term contract.

Terme art. 44 point 4 c. III: a contract of up to four months has the 100%
"limitatamente ai primi due eventi di malattia, mentre dal terzo evento di
malattia in poi si applica unicamente quanto previsto dalla lettera d)",
the rates the other workers have from the fifth event.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from ccnl_engine.sickness.cumulation.worker import SicknessWorker
    from ccnl_engine.sickness.cumulation.year.rules import YearTreatment
    from ccnl_engine.sickness.integration.models import SicknessRules

__all__ = ["CONTRACT_LENGTH_UNKNOWN", "contract_length_issues", "for_contract"]

#: The length of a fixed-term contract is unknown and could lower the carenza.
CONTRACT_LENGTH_UNKNOWN = "sickness_contract_length_unknown"
_WAITING_DAYS = (1, 2, 3)


def for_contract(rules: SicknessRules, worker: SicknessWorker) -> SicknessRules:
    """Return ``rules`` with the carenza by event of the worker's contract.

    Returns:
        ``rules`` itself without a carenza by event.
    """
    events = rules.carenza_by_event
    if events is None:
        return rules
    own = events.for_contract(
        fixed_term=worker.fixed_term, months=worker.contract_months
    )
    return rules.model_copy(update={"carenza_by_event": own})


def contract_length_issues(year: YearTreatment) -> tuple[CalculationIssue, ...]:
    """Return the issue of a contract whose unknown length could lower the pay.

    Returns:
        A provisional missing-fact issue for a fixed-term worker whose
        ``FixedTerm.planned_months`` is not stated, from the event a short
        contract is paid less at; nothing otherwise.
    """
    events, worker, episode = year.rules.carenza_by_event, year.worker, year.episode
    if (
        events is None
        or not worker.fixed_term
        or worker.contract_months is not None
        or (events.exemptions and episode.short_absence_exempt is True)
    ):
        return ()
    short = events.for_contract(fixed_term=True, months=1)
    rank = year.ranks[0]
    if all(short.rate_of(rank, d) == events.rate_of(rank, d) for d in _WAITING_DAYS):
        return ()
    message = (
        f"sickness episode '{episode.episode_id}': the CCNL pays the first days "
        f"less to a contract of up to {events.short_term_months} months; state "
        "its planned length (FixedTerm.planned_months), the rates of a longer "
        "contract are paid meanwhile"
    )
    return (
        CalculationIssue(
            CONTRACT_LENGTH_UNKNOWN,
            message,
            CalculationStatus.PROVISIONAL,
            fact="planned_months",
            capability="sickness",
        ),
    )
