"""Pay the illness that starts while the notice is worked.

The clause owes the normal pay of the hours left to the end of the notice, less
what INPS owes for the same days: the gross pay less the indemnity as it is,
whatever days the worker was sick before.  The notice ends with the
employment, past which a run pays no sick day.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.sickness.cure.rules import cure_terms

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

__all__ = ["NOTICE_UNSTATED", "episode_terms", "notice_due", "notice_issues"]

#: The employment ends and the episode does not say whether in the notice.
NOTICE_UNSTATED = "sickness_during_notice_unstated"
_WHOLE = Decimal(1)
#: No day of the episode is past the comporto: the job ends with the notice.
_NO_LIMIT = 100_000
#: The rules that leave a day unpaid by its number or by the length of the
#: illness (Comunicazione artigianato art. 62 a: no waiting days up to six days).
_NO_LIMITS: dict[str, object] = {
    "cumulation": None,
    "tiers": (),
    "day_bands": (),
    "comporto_windows": (),
    "comporto_bands": (),
    "integration_year_days": None,
    "carenza_by_event": None,
    "short_absences": None,
    "carenza_min_days": None,
    "carenza_first_day_min_days": None,
}


def episode_terms(terms: SicknessTerms, episode: SicknessEpisode) -> SicknessTerms:
    """Return the terms ``episode`` is paid with.

    Returns:
        Those of a thermal cure for a cure, the normal pay less the INPS
        indemnity for an illness of the notice when the CCNL has the clause,
        else ``terms``.
    """
    terms = cure_terms(terms, episode)
    clause = terms.notice_sickness
    if not episode.during_notice or clause is None or terms.rules is None:
        return terms
    ccnl = terms.rules.ccnl.model_copy(
        update={
            "carenza_integration_rate": _WHOLE,
            "full_pay_integration_rate": _WHOLE,
            "max_duration_days": _NO_LIMIT,
            "net_basis": False,
            "provenance": clause.provenance,
            **_NO_LIMITS,
        }
    )
    return replace(
        terms,
        rules=replace(terms.rules, ccnl=ccnl),
        rule=terms.rule.replace("sickness_rules", "notice_sickness"),
        source=clause.provenance.location,
    )


def notice_due(period: EmploymentPeriod | None) -> bool:
    """Return whether the employment ends by an act that opens a notice.

    Returns:
        Whether the last day is stated and the cause is a dismissal or a
        resignation, not for a just cause.
    """
    return (
        period is not None
        and period.ended_by
        in {TerminationCause.DISMISSAL, TerminationCause.RESIGNATION}
        and not period.just_cause
    )


def notice_issues(
    episode: SicknessEpisode, terms: SicknessTerms
) -> tuple[CalculationIssue, ...]:
    """Return the notice of an illness before the end of the employment.

    Returns:
        The notice when the CCNL has the clause, the employment ends by an
        act that opens a notice and the episode does not say whether it
        started while the notice was worked.
    """
    unstated = episode.during_notice is None and not episode.thermal_cure
    if terms.notice_sickness is None or not terms.notice_due or not unstated:
        return ()
    return (
        CalculationIssue(
            code=NOTICE_UNSTATED,
            message=(
                f"sickness episode '{episode.episode_id}': the employment ends and "
                "the CCNL pays an illness that starts while the notice is worked at "
                "the normal pay less the INPS indemnity; the run pays the ordinary "
                "sick pay; state SicknessEpisode.during_notice"
            ),
            status=CalculationStatus.PROVISIONAL,
            fact="during_notice",
            capability="sickness",
            cause=IssueCause.FACT,
            blocks=False,
        ),
    )
