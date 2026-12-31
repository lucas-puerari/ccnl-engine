"""Settle the waiting days of a closed month when a certificate is extended."""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.sickness.day.rules import SickDayKind
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.pay.handlers import episode_pay
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.term.rules import SicknessTerms


def _owed(
    episode: SicknessEpisode, last: date, terms: SicknessTerms
) -> tuple[Decimal, Decimal, Decimal]:
    """Return the pay of the waiting days before this month's first day.

    Returns:
        The carenza, the deduction of the closed days and the payable waiting
        units.
    """
    history = SicknessHistory(terms.history.earlier(episode))
    prior_terms = replace(terms, history=history, counted=Decimal(0))
    pay = present(episode_pay(episode, (episode.started_on, last), prior_terms))
    return pay.carenza, pay.absence, pay.units_of(SickDayKind.CARENZA)


def carenza_adjustment(
    episode: SicknessEpisode, terms: SicknessTerms
) -> tuple[Decimal, Decimal, CalculationDecision] | None:
    """Pay only the increase in closed waiting-day entitlement at today's quota.

    Returns:
        The positive difference, the waiting units taken off in the closed
        months and its decision, or ``None`` when the certificate has not
        increased entitlement.
    """
    employed = terms.employed
    if (
        employed is None
        or terms.rules is None
        or terms.quota is None
        or terms.chain is None
    ):
        return None
    recorded = next(
        (e for e in terms.history.episodes if e.episode_id == episode.episode_id),
        None,
    )
    if recorded is None or recorded.started_on >= employed[0]:
        return None
    last = min(recorded.ended_on, employed[0] - timedelta(days=1))
    old_end = recorded.certified_until or recorded.ended_on
    new_end = max(
        old_end, episode.ended_on, episode.certified_until or episode.ended_on
    )
    if new_end <= old_end:
        return None
    # The treatment reads ended_on as the length known to each run. Keep
    # closed days in the span but do not submit them to the monthly handler.
    previous, taken, units = _owed(episode.through(old_end), last, terms)
    current, due, _ = _owed(episode.through(new_end), last, terms)
    # A day off neither taken off nor paid then has no pay to give back now.
    difference = current - previous - (due - taken)
    if difference <= 0:
        return None
    decision = CalculationDecision(
        capability="sickness",
        status=CalculationStatus.FINAL,
        reason_code="sickness_carenza_extension",
        rule=terms.rule,
        rule_version=terms.rule_version,
        inputs={
            "episode_id": episode.episode_id,
            "closed_from": recorded.started_on.isoformat(),
            "closed_until": last.isoformat(),
            "previous_certified_until": old_end.isoformat(),
            "certified_until": new_end.isoformat(),
            "previous_carenza": previous,
            "current_carenza": current,
            "previous_deduction": taken,
            "current_deduction": due,
        },
        source=terms.source,
        amount=difference,
    )
    return difference, units, decision
