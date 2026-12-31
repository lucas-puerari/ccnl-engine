"""The CCNL pay of a sick segment when part of an agreed diaria is pay.

Commercio, protocollo operatori di vendita art. 12: the treatment is of the
"retribuzione di fatto", full and then half, and art. 11 makes half of the
diaria fissa part of it for the istituti riflessi.  INPS pays nothing for
that half, so the CCNL rate is applied to the whole pay and INPS is set
against the result.  An illness INPS does not recognise leaves the employer its
own part of the other pay
(:mod:`italian_payroll_engine.sickness.day.recognition.rules`), but the whole
CCNL rate of that half: INPS never pays any of it.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.sickness.day.condition.rules import day_conditions
from italian_payroll_engine.sickness.day.rules import SickDayKind
from italian_payroll_engine.sickness.owed.rules import kept_share, owed_treatment
from italian_payroll_engine.variable_pay.piecework.average.policies import (
    profit_between,
)

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.day.rules import SickDaySegment
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.pay.handlers import EpisodePay
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

__all__ = ["ccnl_rate", "treatment_pay"]

_ZERO = Decimal(0)


def ccnl_rate(
    segment: SickDaySegment,
    episode: SicknessEpisode,
    rules: SickPayRules,
    terms: SicknessTerms,
) -> Decimal:
    """Return the CCNL rate of the days of ``segment``, before the INPS floor.

    The rate of a segment is at least the INPS one: a half pay below the
    INPS indemnity reads as the latter; that of an illness INPS denies is
    less the INPS rate.  The CCNL rate is then the one of the treatment of the
    first day, zero in a probation the CCNL pays after.

    Returns:
        The rate the CCNL pays the retribuzione at.
    """
    denied = episode.inps_recognized is False
    netted = denied or segment.worker_rate == segment.inps_rate
    if segment.kind is not SickDayKind.INDEMNIFIED or not netted:
        return segment.worker_rate
    treatment = owed_treatment(rules.treatment(episode, terms.history), episode, rules)
    day = treatment(segment.first_index, segment.first)
    on_probation, _ = day_conditions(rules, day, segment.first, hospital=False)
    return _ZERO if on_probation else day.rate


def _beyond_rate(
    segment: SickDaySegment,
    episode: SicknessEpisode,
    rules: SickPayRules,
    terms: SicknessTerms,
    rate: Decimal,
) -> Decimal:
    """Return the CCNL rate of the elements the insurer pays nothing of.

    A missed check takes a share of the employer's part.  On the fixed pay INPS
    has its own, on these elements the employer's part is the whole.

    Returns:
        ``rate``; after a missed check the share kept of the rate before it.
    """
    if episode.missed_check_on is None or not rate:
        return rate
    index, first = segment.first_index, segment.first
    if segment.kind is SickDayKind.CARENZA:
        # The rate of a waiting day already carries the share a missed check leaves.
        return rate
    day = rules.treatment(episode, terms.history)(index, first)
    return day.rate * kept_share(episode, rules.ccnl.owed, index, first)


def normal_waiting_pay(
    segment: SickDaySegment,
    episode: SicknessEpisode,
    rules: SickPayRules,
    terms: SicknessTerms,
) -> bool:
    """Select the waiting-day wage comparator by the certified length.

    Returns:
        Whether the waiting quota excludes extra worked-pay elements.
    """
    cutoff = rules.ccnl.normal_waiting_until_days
    if cutoff is None or segment.kind is not SickDayKind.CARENZA:
        return False
    last = episode.certified_until or episode.ended_on
    length = (last - episode.started_on).days + 1 + terms.history.offset(episode)
    return length <= cutoff


def waiting_global_issues(
    episode: SicknessEpisode, terms: SicknessTerms, pay: EpisodePay | None
) -> tuple[CalculationIssue, ...]:
    """Report a global waiting comparator using only known pay components.

    Returns:
        A notice when a waiting supplement may need more wage evidence.
    """
    rules = terms.rules
    if rules is None or rules.ccnl.normal_waiting_until_days is None or pay is None:
        return ()
    if not pay.carenza or episode.waiting_monthly_global_addition is not None:
        return ()
    waiting = next(
        segment for segment in pay.segments if segment.kind is SickDayKind.CARENZA
    )
    if normal_waiting_pay(waiting, episode, rules, terms):
        return ()
    return (
        CalculationIssue(
            code="sickness_global_waiting_wage_unknown",
            message="The waiting days use known global-wage components. State any "
            "additional monthly equivalent in waiting_monthly_global_addition, "
            "or zero when there is none.",
            status=CalculationStatus.PROVISIONAL,
            fact="waiting_monthly_global_addition",
            capability="sickness",
            cause=IssueCause.FACT,
        ),
    )


def treatment_pay(
    segment: SickDaySegment,
    episode: SicknessEpisode,
    rules: SickPayRules,
    terms: SicknessTerms,
    base: Decimal,
    month_share: Decimal,
) -> Decimal:
    """Return the CCNL pay of the segment, the agreed share included.

    Args:
        segment: The sick days.
        episode: The episode they belong to.
        rules: The INPS and CCNL rules.
        terms: The facts of the run, with the monthly ``agreed_share`` and the
            average piecework of each day.
        base: Pay of the days of the segment, without the agreed share.
        month_share: Part of the monthly pay the days are.

    Returns:
        The CCNL rate of ``base`` and of the agreed share of the days,
        unrounded, ``base`` at the employer's own rate when INPS denies the
        illness; zero without an agreed share or average piecework.
    """
    if normal_waiting_pay(segment, episode, rules, terms):
        return _ZERO
    profit = profit_between(terms.piecework, segment.first, segment.last)
    agreed = terms.agreed_share
    if (
        rules.ccnl.normal_waiting_until_days is not None
        and segment.kind is SickDayKind.CARENZA
    ):
        agreed += episode.waiting_monthly_global_addition or _ZERO
    if not agreed and not profit:
        return _ZERO
    rate = ccnl_rate(segment, episode, rules, terms)
    denied = episode.inps_recognized is False
    own = base * (segment.worker_rate if denied else rate)
    beyond = agreed * month_share + profit
    return own + beyond * _beyond_rate(segment, episode, rules, terms, rate)
