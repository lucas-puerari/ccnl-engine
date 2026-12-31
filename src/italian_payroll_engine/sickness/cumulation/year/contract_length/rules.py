"""What the length of a fixed-term contract changes in its sick pay.

Terme art. 44 point 4 c. III: a contract of up to four months has the 100%
"limitatamente ai primi due eventi di malattia, mentre dal terzo evento di
malattia in poi si applica unicamente quanto previsto dalla lettera d)",
the rates the other workers have from the fifth event.  Multiservizi art. 11:
the comporto is "limitata ad un periodo massimo pari ad un terzo della durata
del contratto iniziale"
(:func:`~italian_payroll_engine.sickness.comporto.rules.for_worker`).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
    from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
    from italian_payroll_engine.sickness.integration.models import SicknessRules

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


def _unknown(message: str) -> CalculationIssue:
    """Return the issue of a planned length that is not stated.

    Returns:
        A provisional missing-fact issue.
    """
    return CalculationIssue(
        CONTRACT_LENGTH_UNKNOWN,
        message,
        CalculationStatus.PROVISIONAL,
        fact="planned_months",
        capability="sickness",
    )


def _comporto_issues(year: YearTreatment) -> tuple[CalculationIssue, ...]:
    """Return the issue of a comporto that is a part of an unknown length.

    Returns:
        The issue for a fixed-term worker whose sick days pass those of a
        contract of one month; nothing otherwise.
    """
    window, worker, episode = year.window, year.worker, year.episode
    share = None if window is None else window.fixed_term_share
    if (
        window is None
        or share is None
        or not worker.fixed_term
        or worker.contract_months is not None
        or year.window_days(window, episode.ended_on) <= share.days(1)
    ):
        return ()
    return (
        _unknown(
            f"sickness episode '{episode.episode_id}': the CCNL keeps the job of a "
            f"fixed-term worker for 1/{share.divisor} of the length of the contract "
            "at most, and pays no integration past it; state its planned length "
            "(FixedTerm.planned_months), the comporto of a permanent contract "
            "holds meanwhile"
        ),
    )


def contract_length_issues(year: YearTreatment) -> tuple[CalculationIssue, ...]:
    """Return the issues of a contract whose unknown length could lower the pay.

    Returns:
        A provisional missing-fact issue for a fixed-term worker whose
        ``FixedTerm.planned_months`` is not stated, from the event a short
        contract is paid less at or past the comporto of the shortest one;
        nothing otherwise.
    """
    return (*_carenza_issues(year), *_comporto_issues(year))


def _carenza_issues(year: YearTreatment) -> tuple[CalculationIssue, ...]:
    """Return the issue of a carenza by event a short contract is paid less at.

    Returns:
        The issue from that event; nothing otherwise.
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
    return (_unknown(message),)
