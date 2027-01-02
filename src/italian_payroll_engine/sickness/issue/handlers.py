"""Decision and issues of a sickness episode."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.part_time.week.rules import READING
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.sickness.cumulation.handlers import (
    cumulation_inputs,
    cumulation_issues,
    year_issues,
)
from italian_payroll_engine.sickness.cumulation.year.contract_length.rules import (
    contract_length_issues,
)
from italian_payroll_engine.sickness.day.rules import SickDayKind
from italian_payroll_engine.sickness.history.models import relapse_chain
from italian_payroll_engine.sickness.issue.condition.rules import (
    condition_issues,
    therapy_date_notice,
)
from italian_payroll_engine.sickness.issue.continuous.rules import continuous_issues
from italian_payroll_engine.sickness.issue.daily_share import rules as share
from italian_payroll_engine.sickness.issue.restart.rules import restart_issues
from italian_payroll_engine.sickness.issue.rules import fixed_term_fact, payer_issues
from italian_payroll_engine.sickness.notice.rules import notice_issues

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.pay.handlers import EpisodePay
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

__all__ = [
    "BEYOND_COMPORTO",
    "COVER_UNKNOWN",
    "PAID",
    "QUOTA_MISSING",
    "RULE_MISSING",
    "episode_decision",
    "episode_issues",
    "episode_window_notices",
]

CAPABILITY = "sickness"
#: INPS pays a share and the episode states no base INPS reads.
BASE_UNKNOWN = "sickness_inps_base_unknown"
_WINDOW_NOTICE = CalculationIssue(
    code="sickness_earlier_episodes_not_counted",
    message=(
        "No sickness cumulation window was applied. Earlier episodes outside "
        "this relapse chain are not counted in this episode's calculation."
    ),
    status=CalculationStatus.FINAL,
    capability=CAPABILITY,
    cause=IssueCause.CONDITION,
    blocks=False,
)
_AGGREGATE_NOTICE = CalculationIssue(
    code="sickness_annual_episodes_assumed",
    message=(
        "The annual INPS history includes aggregate days without episode records. "
        "For post-cap integration, assume at most two illnesses unless the dated "
        "records already establish more."
    ),
    status=CalculationStatus.FINAL,
    capability=CAPABILITY,
    cause=IssueCause.CONDITION,
    blocks=False,
)
#: Reason of an episode paid from the CCNL and INPS rules.
PAID = "sickness_episode_paid"
#: The CCNL defines no sickness rule: nothing is posted.
RULE_MISSING = "sickness_rule_missing"
#: The CCNL defines no daily quota: nothing is posted.
QUOTA_MISSING = "sickness_daily_quota_missing"
#: Sick days past the comporto: INPS alone pays them.
BEYOND_COMPORTO = "sickness_beyond_comporto"
#: The bundle does not say whether INPS pays the worker.
COVER_UNKNOWN = "sickness_inps_cover_unknown"
#: A regime with a contribution requirement and the contributions unstated.
CONTRIBUTIONS_UNKNOWN = "sickness_daily_contributions_unknown"
_NONE = "none"
_RULE = IssueCause.RULE
_ZERO = Decimal(0)


def _issue(
    code: str, message: str, status: CalculationStatus, fact: str | None = None
) -> CalculationIssue:
    return CalculationIssue(code, message, status, None, fact, CAPABILITY, _RULE)


def _missing(episode: SicknessEpisode, terms: SicknessTerms) -> CalculationIssue:
    """Return the issue of an episode the CCNL data cannot pay.

    Returns:
        An incomplete issue naming the missing rule.
    """
    if terms.rules is None:
        return _issue(
            RULE_MISSING,
            f"sickness episode '{episode.episode_id}': the CCNL data define no "
            "sickness rule (work_rules.sickness_rules); the sick days are left "
            "out of the amounts",
            CalculationStatus.INCOMPLETE,
        )
    return _issue(
        QUOTA_MISSING,
        f"sickness episode '{episode.episode_id}': the CCNL data define no daily "
        "quota (work_rules.absence_rules); the sick days are left out of the "
        "amounts",
        CalculationStatus.INCOMPLETE,
    )


def _certificate_unstated(
    episode: SicknessEpisode, terms: SicknessTerms
) -> tuple[CalculationIssue, ...]:
    """Return the question a day past the ordinary comporto raises.

    Returns:
        The issue when the CCNL protects longer an illness due to a certified
        disability and the episode does not say whether it is one.
    """
    rules = terms.rules
    rule = None if rules is None else rules.ccnl.disability_extension
    if (
        rule is None
        or rule.protected_days is None
        or episode.intensive_support_disability_illness is not None
    ):
        return ()
    return (
        _issue(
            "sickness_intensive_support_unknown",
            "The directly attributable intensive-support disability illness "
            "is not certified in the input; ordinary sickness limits apply "
            "until the episode fact is stated",
            CalculationStatus.PROVISIONAL,
            "intensive_support_disability_illness",
        ),
    )


def episode_issues(
    episode: SicknessEpisode, pay: EpisodePay | None, terms: SicknessTerms
) -> tuple[CalculationIssue, ...]:
    """Return the issues of ``episode`` in the run.

    Returns:
        An incomplete issue for a missing rule; a provisional one for days
        past the comporto and when INPS cover is unknown for indemnified days,
        and the issues of a treatment counted over several episodes.
    """
    if pay is None:
        return (_missing(episode, terms),)
    issues: list[CalculationIssue] = [
        *share.daily_share_issues(episode, pay, terms),
        *share.share_recognition_issues(episode, pay, terms),
        *share.reference_issues(episode, pay, terms),
        *notice_issues(episode, terms),
    ]
    rules = terms.rules
    kinds = {segment.kind for segment in pay.segments}
    if SickDayKind.BEYOND_COMPORTO in kinds:
        issues.extend(_certificate_unstated(episode, terms))
        issues.append(
            _issue(
                BEYOND_COMPORTO,
                f"sickness episode '{episode.episode_id}' lasts past the "
                "comporto of the CCNL: the employer may end the employment "
                "(art. 2110 c. 2 c.c.) and integrates nothing, INPS pays its "
                "share within its yearly days; a longer comporto the CCNL "
                "grants in some cases (comporto prolungato, certified "
                "disability) is not modelled",
                CalculationStatus.PROVISIONAL,
            )
        )
    if (
        rules is not None
        and rules.inps_cover is None
        and any(rules.inps.band_rate(s.first_index) for s in pay.segments)
        and SickDayKind.INDEMNIFIED in kinds
    ):
        issues.append(
            _issue(
                COVER_UNKNOWN,
                f"sickness episode '{episode.episode_id}': the bundle does not "
                "say whether INPS pays the indemnity to this worker (state the "
                "worker category when it is not fixed by the level); the days "
                "are paid as if INPS did not, at the CCNL rate only",
                CalculationStatus.PROVISIONAL,
                terms.cover_fact,
            )
        )
    missing = fixed_term_fact(episode, rules)
    if missing is not None and kinds - {SickDayKind.BEYOND_COMPORTO}:
        code, message, fact = missing
        issues.append(_issue(code, message, CalculationStatus.PROVISIONAL, fact))
    if (
        rules is not None
        and rules.inps.min_daily_contributions is not None
        and episode.daily_contributions is None
        and SickDayKind.INDEMNIFIED in kinds
    ):
        issues.append(
            _issue(
                CONTRIBUTIONS_UNKNOWN,
                f"sickness episode '{episode.episode_id}': the INPS regime pays "
                f"only with {rules.inps.min_daily_contributions} daily "
                "contributions from 1 January of the year before; state "
                "daily_contributions, the INPS share is paid meanwhile",
                CalculationStatus.PROVISIONAL,
                "daily_contributions",
            )
        )
    issues.extend(condition_issues(episode, terms, pay.segments))
    issues.extend(payer_issues(episode, pay, rules))
    issues.extend(restart_issues(episode, pay, rules))
    direct = rules is not None and rules.seasonal_direct is True
    if (pay.inps > _ZERO or (direct and SickDayKind.INDEMNIFIED in kinds)) and (
        pay.inps_base is None
    ):
        issues.append(
            _issue(
                BASE_UNKNOWN,
                f"sickness episode '{episode.episode_id}': INPS pays its share "
                "on the pay before the illness (inps_base), which the episode "
                "does not state in full; the share is computed on the CCNL "
                "daily quota meanwhile",
                CalculationStatus.PROVISIONAL,
                "inps_base",
            )
        )
    if pay.report is not None:
        issues.extend(cumulation_issues(episode, pay.report, terms))
    year = None if rules is None else rules.year(episode, terms.history)
    if year is not None:
        issues.extend((*year_issues(episode, year), *contract_length_issues(year)))
    return (*issues, *continuous_issues(episode, pay, terms))


def _segments(pay: EpisodePay) -> str:
    return ";".join(
        f"{s.first.isoformat()}..{s.last.isoformat()}:{s.kind.value}:"
        f"index={s.first_index}:units={units}:inps={s.inps_rate}:"
        f"worker={s.worker_rate}"
        for s, units in zip(pay.segments, pay.units, strict=True)
    )


def _inputs(
    episode: SicknessEpisode,
    span: tuple[date, date],
    pay: EpisodePay | None,
    terms: SicknessTerms,
) -> dict[str, Decimal | str]:
    rules, quota = terms.rules, terms.quota
    cover = None if rules is None else rules.inps_cover
    inputs: dict[str, Decimal | str] = {
        "episode_id": episode.episode_id,
        "started_on": episode.started_on.isoformat(),
        "ended_on": episode.ended_on.isoformat(),
        "relapse_of": episode.relapse_of or _NONE,
        "sick_from": span[0].isoformat(),
        "sick_until": span[1].isoformat(),
        "divisor_method": _NONE if quota is None else quota.method.value,
        "divisor": _NONE if quota is None else quota.divisor,
        "inps_cover": _NONE if cover is None else str(cover).lower(),
        "inps_recognized": str(episode.inps_recognized).lower(),
    }
    if quota is not None and span[0] in quota.ordinary_days:
        inputs["ordinary_deduction_reading"] = READING
    if rules is not None and rules.ccnl.daily_share_reference_month is not None:
        inputs["employer_share_wage_reference"] = (
            f"{rules.ccnl.daily_share_reference_month:02d}-01 each calendar year"
        )
    if pay is not None:
        inputs |= {
            "segments": _segments(pay),
            "absence": pay.absence,
            "inps_indemnity": pay.inps,
            "employer_integration": pay.integration,
            "carenza_pay": pay.carenza,
            "inps_daily_base": _NONE if pay.inps_base is None else pay.inps_base,
        }
        if pay.report is not None:
            inputs |= cumulation_inputs(pay.report)
    return inputs


def episode_decision(
    episode: SicknessEpisode,
    span: tuple[date, date],
    pay: EpisodePay | None,
    terms: SicknessTerms,
    issues: tuple[CalculationIssue, ...],
) -> CalculationDecision:
    """Return the ``sickness`` decision of ``episode`` in the run.

    Returns:
        A decision whose status is the worst of its issues, with the amount
        paid back for the sick days; no amount when nothing is posted.
    """
    status = CalculationStatus.worst(issue.status for issue in issues)
    return CalculationDecision(
        capability=CAPABILITY,
        status=status,
        reason_code=issues[0].code if issues else PAID,
        rule=terms.rule,
        rule_version=terms.rule_version,
        inputs=_inputs(episode, span, pay, terms),
        source=terms.source,
        amount=None if pay is None else pay.paid,
    )


def episode_window_notices(
    event: SicknessEpisode, pay: EpisodePay | None, terms: SicknessTerms
) -> tuple[CalculationIssue, ...]:
    """Explain the illness count and any missing input for the therapy exception.

    Returns:
        Notices for missing dates or aggregate INPS history, and for earlier
        spells outside the relapse chain if no cross-episode rule or intentional
        per-illness reading applies.
    """
    ccnl = None if terms.rules is None else terms.rules.ccnl
    earlier = terms.history.earlier(event)
    aggregate = (
        ccnl is not None
        and ccnl.post_inps_max_episodes is not None
        and any(
            e.prior_inps_days_in_year and e.started_on.year == event.started_on.year
            for e in (*earlier, event)
        )
    )
    notices = therapy_date_notice(event, ccnl)
    if aggregate:
        notices = (*notices, _AGGREGATE_NOTICE)
    cumulated = (pay is not None and pay.report is not None) or (
        ccnl is not None
        and (ccnl.comporto_calendar_year or bool(ccnl.comporto_windows))
    )
    # A comporto left to equity (maintainer decision of 2026-12-05) or of each
    # illness is counted over the episode by design: no notice.
    equity = ccnl is not None and (ccnl.comporto_by_equity or ccnl.comporto_per_illness)
    chain = relapse_chain(event, terms.history.episodes)
    if not (cumulated or equity) and any(e not in chain for e in earlier):
        return (*notices, _WINDOW_NOTICE)
    return notices
