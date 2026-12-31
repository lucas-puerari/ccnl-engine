"""A daily work allowance retained on qualifying sick days."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.sickness.day.rules import SickDayKind

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.pay.handlers import EpisodePay
    from italian_payroll_engine.sickness.pay.site_allowance.models import (
        HospitalDailyAllowance,
    )
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

_ZERO = Decimal(0)
_ONE = Decimal(1)


def _share(
    episode: SicknessEpisode, day: date, rule: HospitalDailyAllowance
) -> Decimal:
    """Select the share applying to the particular day of illness.

    Returns:
        The hospital, post-discharge or ordinary long-absence share, or zero.
    """
    stays = episode.hospital_stays or ()
    for first, last in stays:
        if first <= day <= last:
            if (day - first).days + 1 >= rule.stay_day:
                return _ONE
            break
    else:
        if any(
            last < day and (last - first).days + 1 >= rule.stay_day
            for first, last in stays
        ):
            return rule.continuation_share
    if (day - episode.started_on).days + 1 >= rule.ordinary_day:
        return rule.continuation_share
    return _ZERO


def hospital_daily_allowance(
    episode: SicknessEpisode, pay: EpisodePay, terms: SicknessTerms
) -> Decimal:
    """Price qualifying absence workdays separately from the sick wage.

    Returns:
        The amount owed for eligible workdays in the run.
    """
    rules, quota = terms.rules, terms.quota
    if rules is None or quota is None:
        return _ZERO
    rule = rules.ccnl.hospital_daily_allowance
    if rule is None or rule.role not in terms.roles:
        return _ZERO
    if terms.paid_by_the_hour:
        return _ZERO
    off = quota.days_off | {quota.rest_day}
    days = (
        s.first + timedelta(days=i)
        for s in pay.segments
        if s.kind in {SickDayKind.INDEMNIFIED, SickDayKind.CARENZA}
        for i in range((s.last - s.first).days + 1)
    )
    return money(
        rule.amount
        * sum((_share(episode, d, rule) for d in days if d.weekday() not in off), _ZERO)
    )
