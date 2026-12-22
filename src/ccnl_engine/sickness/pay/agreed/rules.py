"""The CCNL pay of a sick segment when part of an agreed diaria is pay.

Commercio, protocollo operatori di vendita art. 12: the treatment is of the
"retribuzione di fatto", full and then half, and art. 11 makes half of the
diaria fissa part of it for the istituti riflessi.  INPS pays nothing for
that half, so the CCNL rate is applied to the whole pay and INPS is set
against the result.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.sickness.day.condition import day_conditions
from ccnl_engine.sickness.day.rules import SickDayKind

if TYPE_CHECKING:
    from ccnl_engine.sickness.day.models import SickPayRules
    from ccnl_engine.sickness.day.rules import SickDaySegment
    from ccnl_engine.sickness.models import SicknessEpisode
    from ccnl_engine.sickness.term.rules import SicknessTerms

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
    INPS indemnity reads as the latter.  The CCNL rate is then the one of the
    treatment of the first day, zero in a probation the CCNL pays after.

    Returns:
        The rate the CCNL pays the retribuzione at.
    """
    floored = segment.worker_rate == segment.inps_rate
    if segment.kind is not SickDayKind.INDEMNIFIED or not floored:
        return segment.worker_rate
    day = rules.treatment(episode, terms.history)(segment.first_index, segment.first)
    on_probation, _ = day_conditions(rules, day, segment.first, hospital=False)
    return _ZERO if on_probation else day.rate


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
        terms: The facts of the run, with the monthly ``agreed_share``.
        base: Pay of the days of the segment, without the agreed share.
        month_share: Part of the monthly pay the days are.

    Returns:
        The CCNL rate of ``base`` and of the agreed share of the days,
        unrounded; zero without an agreed share.
    """
    if not terms.agreed_share:
        return _ZERO
    whole = base + terms.agreed_share * month_share
    return whole * ccnl_rate(segment, episode, rules, terms)
