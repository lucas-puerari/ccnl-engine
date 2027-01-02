"""The pay count, the prolonged pay and the disability days of a treatment.

The pieces of
:class:`~italian_payroll_engine.sickness.cumulation.rules.CumulativeTreatment`
that read
:class:`~italian_payroll_engine.sickness.cumulation.pay_count.rules.PayCountRules`,
the full pay of a
:class:`~italian_payroll_engine.sickness.comporto.prolonged.models.ProlongedComporto`
band and
:class:`~italian_payroll_engine.sickness.comporto.disability.models.DisabilityExtension`
(Unionmeccanica-Confapi art. 55).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.cumulation.doubling.rules import (
    doubled_window_days,
)
from italian_payroll_engine.sickness.cumulation.events.rules import continuous_events
from italian_payroll_engine.sickness.cumulation.extended.relapse.rules import (
    relapse_protection,
)
from italian_payroll_engine.sickness.cumulation.pay_count.rules import (
    doubled_short_days,
    excluded_pay_days,
)
from italian_payroll_engine.sickness.cumulation.term.rules import disabled_limit
from italian_payroll_engine.sickness.diagnosis.types import SeriousIllnessKind
from italian_payroll_engine.sickness.window.rules import months_after

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence
    from datetime import date

    from italian_payroll_engine.sickness.cumulation.rules import (
        CcnlDay,
        CumulativeTreatment,
    )
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )
    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = [
    "disability_day",
    "disability_unknown",
    "disability_unpaid",
    "full_pay_days",
    "pay_count",
    "pay_excluded",
    "sick_days",
]


def _months(treatment: CumulativeTreatment, day: date) -> int:
    seniority = treatment.worker.seniority
    return 0 if seniority is None else seniority.months_at(day)


def _excluded(treatment: CumulativeTreatment, day: date) -> frozenset[date]:
    rules = treatment.cumulation.pay_count
    if rules is None:
        return frozenset()
    episodes = (*treatment.earlier, treatment.episode)
    window = (_pay_count_start(treatment, day), day)
    months = _months(treatment, treatment.episode.started_on)
    return excluded_pay_days(rules, episodes, window, months)


def _pay_count_start(treatment: CumulativeTreatment, day: date) -> date:
    """Choose the start for the economic exclusions.

    Returns:
        The start of the rolling window or, if later, of the chain.
    """
    first = treatment.window_first(day)
    if treatment.cumulation.reset_after_days is None:
        return first
    return max(first, treatment.chain[1])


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
    doubled = doubled_short_days(
        rules, episodes, (_pay_count_start(treatment, day), day)
    )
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
        prolungato and the illness passes the comporto breve by its last
        day, of its band (art. 55: "Nell'ipotesi in cui il superamento dei
        suddetti periodi [...] fosse determinato da un evento morboso
        continuativo", the pay settled "al termine del periodo").
    """
    base = treatment.band.full_pay_days
    rule = treatment.cumulation.prolonged
    if rule is None or not treatment.prolonged_limit():
        return base
    ended = treatment.episode.ended_on
    if treatment.comporto_count(ended) <= treatment.band.comporto_days:
        return base
    full = rule.full_pay_of(_months(treatment, treatment.episode.started_on))
    return base if full is None else max(base, full)


def continuous_extension(treatment: CumulativeTreatment, day: date, limit: int) -> int:
    """Find extra protection for continuous illness or a certified relapse.

    Returns:
        The additional job-protection days for this episode and date.
    """
    rule = treatment.cumulation
    extra = relapse_protection(treatment, day, limit)
    if rule.continuous_extension_event_days is not None:
        running = _running_event(treatment, limit, rule.continuous_extension_event_days)
        return extra + rule.continuous_extension_days * running
    if treatment.worker.fixed_term:
        return extra
    if rule.continuous_extension_days and _long_event(treatment, day, limit):
        extra += rule.continuous_extension_days
    if (
        rule.certified_extension_days
        and treatment.episode.serious_illness_kind
        is SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY
    ):
        extra += rule.certified_extension_days
    return extra


def _running_event(
    treatment: CumulativeTreatment, limit: int, longer_than: int
) -> bool:
    """Whether the illness running was in course as the comporto ended.

    The whole length of the illness counts, as the episodes state it.  The
    extension is of the ordinary comporto: a serious illness has its own.

    Returns:
        ``True`` when the continuous event started within the comporto and
        lasts more than ``longer_than`` days.
    """
    if treatment.special_eligible():
        return False
    events = continuous_events((*treatment.earlier, treatment.episode))
    first = events[-1][0].started_on
    length = (events[-1][-1].ended_on - first).days + 1
    return length > longer_than and treatment.comporto_count(first) <= limit


def _long_event(treatment: CumulativeTreatment, day: date, limit: int) -> bool:
    """Count the event, including at most one brief return to work.

    Returns:
        Whether the current event reaches the ordinary limit.
    """
    groups = continuous_events((*treatment.earlier, treatment.episode))
    current = groups[-1]
    start = current[0].started_on
    count = (day - start).days + 1
    if len(groups) > 1:
        before = groups[-2]
        resumed = before[-1].ended_on + timedelta(days=1)
        if start <= months_after(
            resumed, treatment.cumulation.continuous_extension_gap_months
        ):
            count += (resumed - before[0].started_on).days
    return count >= limit


def _extension(treatment: CumulativeTreatment, day: date) -> bool:
    """Whether ``day`` is past the comporto and within the disability days.

    The comporto was passed on the first day counted past it: ``day`` less
    the days counted past it since, and less the days not counted in between
    (those of rest of a count of working days); a later day where a short
    absence counts twice.  The days added are those of that day.

    Returns:
        ``True`` when the comporto count passes the comporto by at most the
        days the disability adds on the day it was passed.
    """
    rule = treatment.cumulation.disability
    if rule is None:
        return False
    count, limit = treatment.comporto_count(day), treatment.comporto_limit()
    if count <= limit:
        return False
    passed = day - timedelta(days=count - limit - 1)
    while treatment.comporto_count(passed - timedelta(days=1)) > limit:
        passed -= timedelta(days=1)
    while treatment.comporto_count(passed) <= limit:
        passed += timedelta(days=1)
    extra = rule.extra_days(_months(treatment, passed), passed)
    return count <= limit + extra


def disability_day(
    treatment: CumulativeTreatment, day: date, ccnl_day: CcnlDay
) -> CcnlDay:
    """Return ``ccnl_day``, kept within the comporto by a disability.

    Returns:
        A day within the comporto at the rate of the disability days for a
        disabled worker; ``ccnl_day`` otherwise.
    """
    rule = treatment.cumulation.disability
    if rule is None or not (
        treatment.worker.disabled is True
        or rule.covers_episode(treatment.episode.serious_illness_kind)
    ):
        return ccnl_day
    if not _extension(treatment, day):
        return ccnl_day
    return replace(
        ccnl_day,
        beyond_comporto=False,
        rate=rule.rate,
        carenza_rate=min(ccnl_day.carenza_rate, rule.rate),
    )


def disability_unpaid(treatment: CumulativeTreatment, span: tuple[date, date]) -> bool:
    """Whether a day of ``span`` is kept by a disability without pay.

    Returns:
        ``True`` with a day of the extension of a disabled worker, when the
        CCNL pays those days nothing (Unionchimica-Confapi art. 45).
    """
    rule = treatment.cumulation.disability
    if (
        rule is None
        or rule.rate
        or not (
            treatment.worker.disabled is True
            or rule.covers_episode(treatment.episode.serious_illness_kind)
        )
    ):
        return False
    days = range((span[1] - span[0]).days + 1)
    return any(_extension(treatment, span[0] + timedelta(days=n)) for n in days)


def disability_unknown(treatment: CumulativeTreatment, day: date) -> bool:
    """Whether an unstated disability could keep ``day`` within the comporto.

    Returns:
        ``True`` when the worker's disability is not stated and ``day`` is
        within the days a disability adds, by the extension or by the
        increase of the comporto (``disabled_comporto_increase``).
    """
    if treatment.worker.disabled is not None:
        return False
    if _extension(treatment, day):
        rule = treatment.cumulation.disability
        return rule is not None and not rule.covers_episode(
            treatment.episode.serious_illness_kind
        )
    limit = treatment.comporto_limit()
    grown = disabled_limit(treatment.cumulation, True, limit)
    return limit < treatment.comporto_count(day) <= grown


def sick_days(
    cumulation: SicknessCumulation,
    episodes: Sequence[SicknessEpisode],
    first: date,
    last: date,
    days: Callable[[date, date], int],
) -> int:
    """Return the sick days from ``first`` to ``last``, measured by ``days``.

    Returns:
        The days of the episodes, those of the short absences the CCNL counts
        twice added once more.
    """
    spans = (e.within(first, last) for e in episodes)
    doubled = doubled_window_days(cumulation.short_doubled, episodes, first, last, days)
    return sum(days(*span) for span in spans if span is not None) + doubled
