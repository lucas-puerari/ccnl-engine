"""Issues of the unstated facts a CCNL sickness treatment depends on."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.sickness.cumulation.hospital_issues.rules import (
    HOSPITAL_STAY_UNKNOWN,
)
from italian_payroll_engine.sickness.day.condition.rules import starts_after_probation
from italian_payroll_engine.sickness.day.rules import SickDayKind
from italian_payroll_engine.sickness.issue.probation.rules import (
    Probation,
    probation_at,
)

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
    from italian_payroll_engine.sickness.day.rules import SickDaySegment
    from italian_payroll_engine.sickness.integration.models import SicknessRules
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.owed.models import OwedSickPay
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

__all__ = [
    "PROBATION_EXTENSION",
    "PROBATION_UNKNOWN",
    "SERVICE_UNKNOWN",
    "WAGE_GUARANTEE",
    "condition_issues",
    "therapy_date_notice",
]

CAPABILITY = "sickness"
#: The CCNL pays after the probation and its end is not stated.
PROBATION_UNKNOWN = "sickness_probation_unknown"
#: The probation is over unless an absence the run does not know extended it.
PROBATION_EXTENSION = "sickness_probation_extension_unknown"
#: The CCNL pays after some months of service and the hire is not stated.
SERVICE_UNKNOWN = "sickness_service_unknown"
#: The CCNL owes less in a cassa integrazione and the episode does not say.
WAGE_GUARANTEE = "sickness_wage_guarantee_not_stated"
#: Days on which the CCNL pays nothing, whatever the facts.
_NO_CCNL_PAY = frozenset({SickDayKind.BEYOND_COMPORTO, SickDayKind.FIXED_TERM_LIMIT})


def condition_issues(
    episode: SicknessEpisode, terms: SicknessTerms, segments: tuple[SickDaySegment, ...]
) -> tuple[CalculationIssue, ...]:
    """Return the issues of the unstated facts a CCNL treatment depends on.

    Returns:
        A provisional missing-fact issue for each fact that could change the
        pay of a day within the comporto: the hospital stays of a CCNL that
        pays them apart, unless the probation covers the episode; the end of
        the probation of a CCNL that pays after it, when the CCNL pays the
        episode something and the probation can still last; the hire, for one
        that pays after some months of service.  A notice where the CCNL owes a
        share of its pay in a cassa integrazione not stated.
    """
    rules = terms.rules
    open_days = [s for s in segments if s.kind not in _NO_CCNL_PAY]
    if rules is None or not open_days:
        return ()
    name = f"sickness episode '{episode.episode_id}'"
    issues: list[CalculationIssue] = []
    after = starts_after_probation(rules)
    until = rules.worker.probation_until if after else None
    stays_unknown = (
        rules.ccnl.hospital_employer_share is not None
        and episode.hospital_stays is None
    )
    if stays_unknown and (until is None or episode.ended_on > until):
        issues.append(
            CalculationIssue(
                HOSPITAL_STAY_UNKNOWN,
                f"{name}: the CCNL pays a share of the pay on the days of a "
                "hospital stay; state the stays of the episode "
                "(SicknessEpisode.hospital_stays), none is paid meanwhile",
                CalculationStatus.PROVISIONAL,
                fact="hospital_stays",
                capability=CAPABILITY,
            )
        )
    paid = any(s.worker_rate > s.inps_rate for s in open_days)
    entitlement = rules.ccnl.entitlement
    months = None if entitlement is None else entitlement.service_months
    if months is not None and paid and rules.worker.hired_on is None:
        issues.append(
            CalculationIssue(
                SERVICE_UNKNOWN,
                f"{name}: the CCNL pays the sickness after {months} months of "
                "service; state the hire (EmploymentPeriod.started_on), the "
                "treatment is paid meanwhile",
                CalculationStatus.PROVISIONAL,
                capability=CAPABILITY,
                cause=IssueCause.CONDITION,
            )
        )
    if after and rules.worker.probation_until is None and (paid or stays_unknown):
        issues.extend(_probation(episode, terms, rules.worker, name))
    issues.extend(_wage_guarantee(episode, rules.ccnl.owed, name))
    return tuple(issues)


def therapy_date_notice(
    episode: SicknessEpisode, rules: SicknessRules | None
) -> tuple[CalculationIssue, ...]:
    """Ask for dated certification rather than using a general illness flag.

    Returns:
        A non-blocking notice if the post-INPS clause needs certified dates
        and a serious illness was flagged without any; otherwise nothing.
    """
    if (
        episode.serious_illness is not True
        or rules is None
        or not rules.post_inps_certified_days_only
        or episode.excluded_comporto_days
    ):
        return ()
    return (
        CalculationIssue(
            "sickness_therapy_dates_unstated",
            f"sickness episode '{episode.episode_id}': state certified life-saving "
            "therapy, related hospital and side-effect absence dates in "
            "SicknessEpisode.excluded_comporto_days; ordinary post-INPS limits "
            "apply without those dates",
            CalculationStatus.PROVISIONAL,
            capability=CAPABILITY,
            cause=IssueCause.CONDITION,
            blocks=False,
        ),
    )


def _wage_guarantee(
    episode: SicknessEpisode, owed: OwedSickPay | None, name: str
) -> tuple[CalculationIssue, ...]:
    """Return the notice of a cassa integrazione the episode does not state.

    Returns:
        A notice under a CCNL that then owes a share of its sick pay;
        nothing when the episode says whether there was one.
    """
    share = None if owed is None else owed.wage_guarantee_share
    if share is None or episode.in_wage_guarantee is not None:
        return ()
    return (
        CalculationIssue(
            WAGE_GUARANTEE,
            f"{name}: the CCNL owes {share:.0%} of its sick pay to a worker whose "
            "hours a cassa integrazione reduces; the whole sick pay is paid; "
            "state SicknessEpisode.in_wage_guarantee",
            CalculationStatus.FINAL,
            capability=CAPABILITY,
            cause=IssueCause.CONDITION,
            blocks=False,
        ),
    )


def _probation(
    episode: SicknessEpisode, terms: SicknessTerms, worker: SicknessWorker, name: str
) -> tuple[CalculationIssue, ...]:
    """Return the issue of an unstated end of the probation, if it matters.

    Returns:
        The missing fact while the longest probation of the law lasts; a
        notice while an absence the run does not know can have extended it;
        nothing later.
    """
    found = probation_at(worker, episode.started_on, terms.history.episodes)
    if found is Probation.OVER:
        return ()
    if found is Probation.IF_EXTENDED:
        return (
            CalculationIssue(
                PROBATION_EXTENSION,
                f"{name}: the CCNL pays its treatment after the periodo di prova, "
                "whose ordinary maximum has passed unless an absence "
                "extends it (D.Lgs. 104/2022 art. 7 c. 3); the treatment is paid; "
                "state EmploymentPeriod.probation_until if it was extended",
                CalculationStatus.FINAL,
                capability=CAPABILITY,
                cause=IssueCause.CONDITION,
                blocks=False,
            ),
        )
    return (
        CalculationIssue(
            PROBATION_UNKNOWN,
            f"{name}: the CCNL pays its treatment after the periodo di "
            "prova; state its end (EmploymentPeriod.probation_until), the "
            "treatment is paid meanwhile",
            CalculationStatus.PROVISIONAL,
            fact="probation_until",
            capability=CAPABILITY,
        ),
    )
