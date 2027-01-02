"""Annual day counters and the optional reference-wage employer supplement.

INPS pays the days of at most 180 days of sickness in a calendar year, the
unpaid ones included (circ. 120/2004, annex 2: "giornate comprensive di
carenza, domeniche e festività").  A sickness that goes on into the next year
has up to 180 days more, with one waiting period and one rate (circ. 9/1983,
circ. 145/1993 point 6):

- at once when the days of the first year had not run out;
- else when the job goes on "con oneri retributivi, sia pure limitati, a
  carico dell'azienda" (circ. 144/1988) on that 1 January;
- in the first of the years after its start only: later work must have been
  resumed.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import Decimal
from enum import StrEnum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.models import SicknessEpisode

_ZERO = Decimal(0)


class JobState(StrEnum):
    """What the job bears on 1 January, INPS having run out of days before it.

    Attributes:
        PAID: The employer pays a part of the day.
        UNPAID: The job goes on within the comporto, with no pay for the day.
        SUSPENDED: The comporto has ended.
    """

    PAID = "paid"
    UNPAID = "unpaid"
    SUSPENDED = "suspended"


@dataclass
class InpsDays:
    """Sick days per calendar year, counted as days are walked.

    ``used`` counts the sick days, ``short_term`` the days of a yearly
    fixed-term limit (D.L. 463/1983 art. 5 c. 3, the agricultural lists).
    The days of an illness INPS has not recognised are counted apart, per
    episode, in ``denied`` (:meth:`apart`): annex 2 counts those lost to a late
    or missing certificate, which the episode does not tell from a refusal of
    the illness.  ``exhausted`` holds the years whose days ran out before 31
    December, ``restarts`` what the job bore on the 1 January after each.
    """

    used: dict[int, int] = field(default_factory=dict)
    short_term: dict[int, int] = field(default_factory=dict)
    employer_share: dict[int, int] = field(default_factory=dict)
    denied: dict[str, dict[int, int]] = field(default_factory=dict)
    paid: dict[int, int] = field(default_factory=dict)
    exhausted: set[int] = field(default_factory=set)
    restarts: dict[int, JobState] = field(default_factory=dict)

    def seed_prior(
        self, episode: SicknessEpisode, first: date, rules: SickPayRules
    ) -> None:
        """Use a certified aggregate once, before the episode's first day."""
        prior = episode.prior_inps_days_in_year
        if (
            rules.ccnl.post_inps_max_episodes is None
            or prior is None
            or first != episode.started_on
        ):
            return
        self.used[first.year] = max(prior, self.used.get(first.year, 0))

    def take(self, day: date, limit: int) -> bool:
        """Count sick ``day`` when the year has room left.

        Returns:
            Whether ``day`` is within the days of its year.
        """
        return take(self.used, day, limit - self.paid.get(day.year, 0))

    def pays(
        self, day: date, since: date, limit: int, job: JobState | None
    ) -> tuple[bool, JobState | None]:
        """Count ``day`` of a sickness and tell whether INPS pays it.

        Args:
            day: The sick day, paid or not.
            since: First day of the sickness without a break.
            limit: The maximum of a calendar year.
            job: What the job bears on ``day``, given on 1 January only.

        Returns:
            Whether the day is within the INPS days, and what the job bore on
            1 January when that decides it.
        """
        within = self.take(day, limit)
        if not within:
            self.exhausted.add(day.year)
        if job is not None and day.year - 1 in self.exhausted:
            self.restarts[day.year] = job
        years = day.year - since.year
        if not within or years != 1:
            return within and years == 0, None
        state = self.restarts.get(day.year)
        return state is not JobState.SUSPENDED, state

    def apart(self, episode_id: str) -> InpsDays:
        """Return the counter of an episode INPS has not recognised.

        Its days are counted within the room the other sick days of the year
        leave; they use none of that room for later episodes.

        Returns:
            A counter of the days of ``episode_id`` alone, read against the
            days of ``self``, sharing its other counters.
        """
        return InpsDays(
            self.denied.setdefault(episode_id, {}),
            self.short_term,
            self.employer_share,
            paid=self.used,
            exhausted=self.exhausted,
            restarts=self.restarts,
        )


def take(used: dict[int, int], day: date, limit: int) -> bool:
    """Count the day against the annual limit.

    Returns:
        Whether there is room for this day.
    """
    count = used.get(day.year, 0)
    if count >= limit:
        return False
    used[day.year] = count + 1
    return True


def daily_share(
    episode: SicknessEpisode,
    day: date,
    rules: SickPayRules,
    days: InpsDays,
    *,
    beyond_comporto: bool,
    chain_days: int,
) -> Decimal:
    """Select and count the employer share only on eligible days.

    Returns:
        The additional fraction of the reference wage, or zero.
    """
    share = rules.ccnl.annual_daily_share
    minimum = rules.ccnl.daily_share_min_days
    limit = _annual_limit(rules, day, episode.continuous_work_days_before)
    if share is None or minimum is None or limit is None or beyond_comporto:
        return _ZERO
    if (
        episode.inps_recognized is not True
        or day.year not in (episode.contractual_daily_wage_by_year or {})
        or chain_days <= minimum
    ):
        return _ZERO
    return share if take(days.employer_share, day, limit) else _ZERO


def _annual_limit(rules: SickPayRules, day: date, worked: int | None) -> int | None:
    """Return the days a year the share is paid on ``day``, if any.

    A fixed-term worker takes the share of ``fixed_term_daily_share`` from
    its day of the employment (the hiring day being the first), when the
    hiring day is known.

    Returns:
        The annual limit; ``None`` when the worker is not paid the share.
    """
    if not rules.fixed_term:
        return rules.ccnl.daily_share_annual_max_days
    fixed = rules.ccnl.fixed_term_daily_share
    hired = rules.worker.hired_on
    if fixed is None or hired is None or not fixed.has_work_streak(worked):
        return None
    if day < hired + timedelta(days=fixed.from_day - 1):
        return None
    return fixed.annual_max_days
