"""The days past the comporto of a worker with tuberculosis, by the month."""

from __future__ import annotations

from calendar import monthrange
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.sickness.day.rules import SickDayKind
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.window.rules import day_after_months

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.pay.handlers import EpisodePay
    from italian_payroll_engine.sickness.pay.tuberculosis.models import (
        TuberculosisAllowance,
    )
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

__all__ = ["tuberculosis_allowance"]

_ZERO = Decimal(0)


def _kept_to(episode: SicknessEpisode, rule: TuberculosisAllowance) -> date:
    """Return the first day the job is no longer kept.

    Returns:
        The later of the end counted from the illness and, after a hospital
        stay, the one counted from the last discharge.
    """
    ends = [day_after_months(episode.started_on, rule.kept_months)]
    ends.extend(
        day_after_months(last + timedelta(days=1), rule.after_discharge_months)
        for _, last in episode.hospital_stays or ()
    )
    return max(ends)


def tuberculosis_allowance(
    episode: SicknessEpisode, pay: EpisodePay, terms: SicknessTerms
) -> Decimal:
    """Return the sum of the days past the comporto while the job is kept.

    Returns:
        The share of the monthly sum, by the days of the calendar month; zero
        for another diagnosis or a CCNL without the clause.
    """
    rule = None if terms.rules is None else terms.rules.ccnl.tuberculosis_allowance
    if (
        rule is None
        or episode.serious_illness_kind is not SeriousIllnessKind.TUBERCULOSIS_CARE
    ):
        return _ZERO
    kept_to = _kept_to(episode, rule)
    due = _ZERO
    for segment in pay.segments:
        if segment.kind is not SickDayKind.BEYOND_COMPORTO:
            continue
        last = min(segment.last, kept_to - timedelta(days=1))
        days = max((last - segment.first).days + 1, 0)
        whole = monthrange(segment.first.year, segment.first.month)[1]
        due += rule.monthly * days / whole
    return money(due)
