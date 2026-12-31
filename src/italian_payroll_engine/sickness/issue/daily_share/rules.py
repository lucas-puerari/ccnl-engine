"""Missing facts of the employer sickness supplements INPS recognition conditions."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.fixed_term.continuity.rules import (
    short_service_notice,
)
from italian_payroll_engine.sickness.day.rules import SickDayKind
from italian_payroll_engine.sickness.fund.rules import fund_issues
from italian_payroll_engine.sickness.pay.reference.rules import episode_wages

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.pay.handlers import EpisodePay
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

_PAID = frozenset({SickDayKind.CARENZA, SickDayKind.INDEMNIFIED})


def daily_share_issues(
    episode: SicknessEpisode, pay: EpisodePay, terms: SicknessTerms
) -> tuple[CalculationIssue, ...]:
    """Flag missing facts needed for an employer daily supplement.

    Returns:
        Provisional issues; with the inputs complete, the notice of a fixed-term
        worker whose days of work are assumed, if any.
    """
    rules = terms.rules
    if rules is None or rules.ccnl.annual_daily_share is None:
        return ()
    fixed = rules.ccnl.fixed_term_daily_share
    if terms.fixed_term:
        if fixed is None:
            return ()
        if not fixed.has_work_streak(episode.continuous_work_days_before):
            return _missing_work_streak(episode)
    if episode.inps_recognized is None:
        return (
            CalculationIssue(
                "sickness_recognition_unknown",
                "Employer daily supplement requires INPS recognition; "
                "no supplement is paid without this fact",
                CalculationStatus.PROVISIONAL,
                None,
                "inps_recognized",
                "sickness",
                IssueCause.RULE,
            ),
        )
    if episode.inps_recognized and any(
        day.year not in (episode.contractual_daily_wage_by_year or {})
        for day in pay.sick_days
    ):
        return (
            CalculationIssue(
                "sickness_reference_wage_unknown",
                "Employer daily supplement requires the contractual daily wage "
                "on the reference date; no supplement is paid without it",
                CalculationStatus.PROVISIONAL,
                None,
                "contractual_daily_wage_by_year",
                "sickness",
                IssueCause.RULE,
            ),
        )
    return _continuity(pay, terms)


def _missing_work_streak(episode: SicknessEpisode) -> tuple[CalculationIssue, ...]:
    """Flag an unknown work streak on a potentially recognized episode.

    Returns:
        The missing-fact issue, or nothing if the streak or refusal is known.
    """
    if (
        episode.continuous_work_days_before is not None
        or episode.inps_recognized is False
    ):
        return ()
    return (
        CalculationIssue(
            "sickness_continuous_work_unknown",
            "State certified continuous work days with this employer before sickness.",
            CalculationStatus.PROVISIONAL,
            fact="continuous_work_days_before",
            capability="sickness",
        ),
    )


def _continuity(pay: EpisodePay, terms: SicknessTerms) -> tuple[CalculationIssue, ...]:
    """Return the notice of a fixed-term worker paid the share early.

    Returns:
        :func:`~italian_payroll_engine.employment.fixed_term.continuity.rules.
        short_service_notice` of the first day with the share; nothing without one.
    """
    rules = terms.rules
    clause = None if rules is None else rules.ccnl.fixed_term_daily_share
    hired = None if rules is None else rules.worker.hired_on
    first = next((s.first for s in pay.segments if s.daily_share), None)
    if clause is None or hired is None or first is None or not terms.fixed_term:
        return ()
    return short_service_notice(hired, first, clause.from_day, "sickness")


def share_recognition_issues(
    episode: SicknessEpisode, pay: EpisodePay, terms: SicknessTerms
) -> tuple[CalculationIssue, ...]:
    """Flag an unknown recognition of an employer share that requires it.

    Pubblici esercizi art. 250 c. 3: the 28% "non è dovuta se l'INPS non
    riconosce per qualsiasi motivo l'indennità a suo carico".

    Returns:
        A provisional ``sickness_recognition_unknown`` issue when the rules
        add an employer share to indemnified days and the recognition is not
        stated, else an empty tuple.
    """
    rules = terms.rules
    if (
        rules is None
        or (rules.ccnl.employer_share is None and rules.indemnity_additions is None)
        or episode.inps_recognized is not None
        or all(s.kind is not SickDayKind.INDEMNIFIED for s in pay.segments)
    ):
        return ()
    return (
        CalculationIssue(
            "sickness_recognition_unknown",
            "The employer share is due only when INPS recognizes the "
            "indemnity; no share is paid without this fact",
            CalculationStatus.PROVISIONAL,
            None,
            "inps_recognized",
            "sickness",
            IssueCause.RULE,
        ),
    )


def reference_issues(
    episode: SicknessEpisode, pay: EpisodePay, terms: SicknessTerms
) -> tuple[CalculationIssue, ...]:
    """Flag the facts missing for an integration on a contractual wage.

    Returns:
        The ``missing_fact`` blocker of an unstated cassa extra legem
        membership; a provisional ``sickness_reference_wage_unknown`` issue
        when the CCNL target is a share of the contractual daily wage and a
        year of a waiting or indemnified day has none; else nothing.
    """
    issues = list(fund_issues(pay, unstated=terms.fund_unstated))
    rules = terms.rules
    wages = episode_wages(episode, terms)
    if (
        rules is not None
        and rules.ccnl.reference_wage_base
        and any(
            s.kind in _PAID and year not in wages
            for s in pay.segments
            for year in range(s.first.year, s.last.year + 1)
        )
    ):
        issues.append(
            CalculationIssue(
                "sickness_reference_wage_unknown",
                "The CCNL sickness treatment is a share of the contractual "
                "daily wage of each year; no integration is paid without it",
                CalculationStatus.PROVISIONAL,
                None,
                "contractual_daily_wage_by_year",
                "sickness",
                IssueCause.RULE,
            )
        )
    return tuple(issues)
