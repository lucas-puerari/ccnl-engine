"""Issues raised when a sickness rule depends on hospital stay facts."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.results import CumulationReport
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

#: A day is paid at the reduced rate and hospital stays are not modelled.
HOSPITAL_STAY = "sickness_hospital_stay_not_modelled"
#: A day is paid at the reduced rate and the hospital stays are not stated.
HOSPITAL_STAY_UNKNOWN = "sickness_hospital_stays_unknown"
#: A stay ends within the episode and its convalescence is not stated.
CONVALESCENCE_UNKNOWN = "sickness_convalescence_unknown"


def hospital_issue(
    episode: SicknessEpisode, report: CumulationReport, terms: SicknessTerms
) -> CalculationIssue | None:
    """Return the issue of a hospital stay that could change pay or comporto.

    Returns:
        For a CCNL that pays long stays in full, a missing-fact issue when
        the stays are not stated; for one that pays them as the other days,
        that issue past the comporto alone; for one without a rule, an issue
        that stays are not modelled; ``None`` without reduced days.
    """
    name = f"sickness episode '{episode.episode_id}'"
    rules = terms.rules
    cumulation = None if rules is None else rules.ccnl.cumulation
    if cumulation is not None and cumulation.hospital_excluded_from_counts:
        if episode.hospital_stays is None:
            return CalculationIssue(
                code=HOSPITAL_STAY_UNKNOWN,
                capability="sickness",
                message=(
                    f"{name}: state hospital_stays to determine the sick-pay "
                    "and comporto counts"
                ),
                status=CalculationStatus.PROVISIONAL,
                fact="hospital_stays",
            )
        return _convalescence_issue(episode, cumulation.convalescence_max_days)
    stays = None if cumulation is None else cumulation.hospital_comporto
    if stays is not None and stays.pay_as_other_days:
        return _comporto_issue(name) if report.stays_reach else None
    stays_read = _stays_read(cumulation, rules)
    if not report.reduced or (stays_read and episode.hospital_stays is not None):
        return None
    if stays_read:
        return CalculationIssue(
            code=HOSPITAL_STAY_UNKNOWN,
            capability="sickness",
            message=(
                f"{name}: days are paid at the reduced rate; a hospital stay "
                "the CCNL pays in full could change them: state the stays of "
                "the episode (SicknessEpisode.hospital_stays)"
            ),
            status=CalculationStatus.PROVISIONAL,
            fact="hospital_stays",
        )
    return CalculationIssue(
        code=HOSPITAL_STAY,
        capability="sickness",
        message=(
            f"{name}: days are paid at the reduced rate; a hospital stay the "
            "CCNL could pay in full is not modelled for it"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.RULE,
    )


def _stays_read(
    cumulation: SicknessCumulation | None, rules: SickPayRules | None
) -> bool:
    """Return whether the pay of a reduced day reads the hospital stays.

    Returns:
        Whether the CCNL pays long stays in full, has a pay count of its own
        or leaves the stays out of the days a year pays.
    """
    paid_apart = cumulation is not None and (
        cumulation.hospital_stay is not None or cumulation.pay_count is not None
    )
    return paid_apart or (
        rules is not None and rules.ccnl.integration_year_hospital_exempt
    )


def _comporto_issue(name: str) -> CalculationIssue:
    return CalculationIssue(
        code=HOSPITAL_STAY_UNKNOWN,
        capability="sickness",
        message=(
            f"{name}: days are past the comporto; the hospital stays are left "
            "out of it and pay the days past it: state the stays of the "
            "illnesses counted (SicknessEpisode.hospital_stays)"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="hospital_stays",
    )


def _convalescence_issue(
    episode: SicknessEpisode, max_days: int | None
) -> CalculationIssue | None:
    """Return the issue of a convalescence the counts could leave out.

    Returns:
        A missing-fact issue when the CCNL leaves convalescences out, a
        stay ends before the episode does and none is stated; else ``None``.
    """
    stays = episode.hospital_stays or ()
    if max_days is None or episode.convalescence is not None:
        return None
    if not any(last < episode.ended_on for _, last in stays):
        return None
    return CalculationIssue(
        code=CONVALESCENCE_UNKNOWN,
        capability="sickness",
        message=(
            f"sickness episode '{episode.episode_id}': a certified continuous "
            "convalescence after the hospital stay is left out of the sick-pay "
            "and comporto counts: state it (SicknessEpisode.convalescence, "
            "() for none)"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="convalescence",
    )


def stays_issue(
    episode: SicknessEpisode, report: CumulationReport, terms: SicknessTerms
) -> CalculationIssue | None:
    """Return the issue of :func:`hospital_issue` for a CCNL with a clause.

    Returns:
        ``None`` for a CCNL read and found without a clause on hospital stays
        (``SicknessCumulation.no_hospital_clause``): a stay changes nothing.
    """
    cumulation = None if terms.rules is None else terms.rules.ccnl.cumulation
    if cumulation is not None and cumulation.no_hospital_clause is not None:
        return None
    return hospital_issue(episode, report, terms)
