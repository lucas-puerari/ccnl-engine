"""The pay count, the prolonged pay and the disability days of a treatment.

The pieces of :class:`~ccnl_engine.sickness.cumulation.rules.CumulativeTreatment`
that read :class:`~ccnl_engine.sickness.cumulation.pay_count.PayCountRules`,
the full pay of a :class:`~ccnl_engine.sickness.comporto.models.ProlongedComporto`
band and :class:`~ccnl_engine.sickness.comporto.disability.DisabilityExtension`
(Unionmeccanica-Confapi art. 55).
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from ccnl_engine.sickness.cumulation.pay_count import (
    doubled_short_days,
    excluded_pay_days,
)

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.sickness.cumulation.rules import CcnlDay, CumulativeTreatment

__all__ = [
    "disability_day",
    "disability_unknown",
    "full_pay_days",
    "pay_count",
    "pay_excluded",
]


def _months(treatment: CumulativeTreatment, day: date) -> int:
    seniority = treatment.worker.seniority
    return 0 if seniority is None else seniority.months_at(day)


def _excluded(treatment: CumulativeTreatment, day: date) -> frozenset[date]:
    rules = treatment.cumulation.pay_count
    if rules is None:
        return frozenset()
    episodes = (*treatment.earlier, treatment.episode)
    window = (treatment.window_first(day), day)
    months = _months(treatment, treatment.episode.started_on)
    return excluded_pay_days(rules, episodes, window, months)


def pay_count(treatment: CumulativeTreatment, day: date, count: int) -> int:
    """Return the pay count of ``day`` from the sick days of the window.

    Returns:
        ``count`` plus the days of the short absences counted twice, less
        the days left out; ``count`` without pay count rules.
    """
    rules = treatment.cumulation.pay_count
    if rules is None:
        return count
    episodes = (*treatment.earlier, treatment.episode)
    doubled = doubled_short_days(rules, episodes, (treatment.window_first(day), day))
    return count + doubled - len(_excluded(treatment, day))


def pay_excluded(treatment: CumulativeTreatment, day: date) -> bool:
    """Whether ``day`` is left out of the pay count, and so paid in full.

    Returns:
        ``True`` for a day of a long stay or illness within the maximum.
    """
    return day in _excluded(treatment, day)


def full_pay_days(treatment: CumulativeTreatment) -> int:
    """Return the full-pay days of the band, or of the comporto prolungato.

    Returns:
        The larger of the band's and, when the history reaches the comporto
        prolungato, of its band.
    """
    base = treatment.band.full_pay_days
    rule = treatment.cumulation.prolonged
    if rule is None or not treatment.prolonged_limit():
        return base
    full = rule.full_pay_of(_months(treatment, treatment.episode.started_on))
    return base if full is None else max(base, full)


def _extension(treatment: CumulativeTreatment, day: date) -> bool:
    """Whether ``day`` is past the comporto and within the disability days.

    Returns:
        ``True`` when the comporto count passes the comporto by at most the
        days the disability adds on ``day``.
    """
    rule = treatment.cumulation.disability
    if rule is None:
        return False
    count, limit = treatment.comporto_count(day), treatment.comporto_limit()
    extra = rule.extra_days(_months(treatment, day), day)
    return limit < count <= limit + extra


def disability_day(
    treatment: CumulativeTreatment, day: date, ccnl_day: CcnlDay
) -> CcnlDay:
    """Return ``ccnl_day``, kept within the comporto by a disability.

    Returns:
        A day within the comporto at the rate of the disability days for a
        disabled worker; ``ccnl_day`` otherwise.
    """
    rule = treatment.cumulation.disability
    if rule is None or treatment.worker.disabled is not True:
        return ccnl_day
    if not _extension(treatment, day):
        return ccnl_day
    return replace(
        ccnl_day,
        beyond_comporto=False,
        rate=rule.rate,
        carenza_rate=min(ccnl_day.carenza_rate, rule.rate),
    )


def disability_unknown(treatment: CumulativeTreatment, day: date) -> bool:
    """Whether an unstated disability could keep ``day`` within the comporto.

    Returns:
        ``True`` when the worker's disability is not stated and ``day`` is
        within the days a disability adds.
    """
    return treatment.worker.disabled is None and _extension(treatment, day)
