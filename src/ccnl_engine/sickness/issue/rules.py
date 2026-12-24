"""The facts a sickness episode lacks, and the therapy days it pays short."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.sickness.diagnosis import SeriousIllnessKind
from ccnl_engine.sickness.hospital.rules import dependants_issue
from ccnl_engine.sickness.seasonal.rules import payer_notice

if TYPE_CHECKING:
    from ccnl_engine.agreement.models import CCNL
    from ccnl_engine.decision.models import CalculationIssue
    from ccnl_engine.sickness.day.models import SickPayRules
    from ccnl_engine.sickness.models import SicknessEpisode
    from ccnl_engine.sickness.pay.handlers import EpisodePay

__all__ = [
    "AGRICULTURAL_DAYS_UNKNOWN",
    "PRIOR_WORK_UNKNOWN",
    "THERAPY_VARIANT",
    "fixed_term_fact",
    "payer_issues",
    "therapy_path",
]

#: A fixed-term episode does not state the days of work before it.
PRIOR_WORK_UNKNOWN = "sickness_fixed_term_prior_work_unknown"
#: An operaio agricolo a tempo determinato does not state the elenchi days.
AGRICULTURAL_DAYS_UNKNOWN = "sickness_agricultural_days_unknown"
#: Variant of the limitation of a CCNL that pays the days of life-saving
#: therapies in full, out of the comporto (Comparto Sanità art. 41 c. 1).
THERAPY_VARIANT = "life_saving_therapy_counted"
_THERAPY = SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY


def fixed_term_fact(
    episode: SicknessEpisode, rules: SickPayRules | None
) -> tuple[str, str, str] | None:
    """Return the code, message and fact of the days a fixed-term episode lacks.

    Returns:
        For a regime INPS pays directly (operai agricoli) without the days
        in the elenchi, or for another fixed-term contract without the days
        of work of the 12 months before, the provisional issue's code,
        message and fact; ``None`` otherwise.
    """
    if rules is None or not rules.fixed_term:
        return None
    name = f"sickness episode '{episode.episode_id}'"
    if rules.paid_directly:
        if episode.agricultural_days is not None:
            return None
        return (
            AGRICULTURAL_DAYS_UNKNOWN,
            (
                f"{name}: INPS pays an operaio agricolo a tempo determinato for "
                "the days of registration in the elenchi of the year before (at "
                "most 180), with 51 of them or 51 of the current year (then 30); "
                "state agricultural_days, the days are paid up to 180 a year"
            ),
            "agricultural_days",
        )
    if episode.prior_worked_days is not None:
        return None
    return (
        PRIOR_WORK_UNKNOWN,
        (
            f"{name}: a fixed-term contract pays sickness for no more days than "
            "those of work in the 12 months before (D.L. 463/1983 art. 5); state "
            "prior_worked_days, the days are paid without that limit"
        ),
        "prior_worked_days",
    )


def payer_issues(
    episode: SicknessEpisode, pay: EpisodePay, rules: SickPayRules | None
) -> tuple[CalculationIssue, ...]:
    """Return the notices on the measure and the payer of the INPS indemnity.

    Returns:
        Those of a hospital stay without stated dependants and of a seasonal
        contract whose payer is not known, when INPS pays a day of the run.
    """
    if rules is None or not any(s.inps_rate for s in pay.segments):
        return ()
    return (
        *dependants_issue(episode, pay, rules),
        *payer_notice(rules.seasonal_direct, rules.ccnl.seasonal_advanced, "sickness"),
    )


def therapy_path(
    ccnl: CCNL | None,
    event: SicknessEpisode,
    pay: EpisodePay | None,
    earlier: tuple[SicknessEpisode, ...],
) -> tuple[str, ...]:
    """Return the path of a sick pay reduced with days of therapy counted in.

    Args:
        ccnl: The CCNL of the run, ``None`` without one.
        event: The episode of the run.
        pay: Its amounts in the run, ``None`` when it is not paid.
        earlier: The episodes recorded by earlier runs.

    Returns:
        ``<ccnl_id>/life_saving_therapy_counted`` when a day of the run is
        paid less than in full and an episode states a serious illness or
        days out of the comporto; nothing otherwise.
    """
    if ccnl is None:
        return ()
    reduced = pay is None or any(s.worker_rate < 1 for s in pay.segments)
    stated = any(
        e.serious_illness
        or e.serious_illness_kind is _THERAPY
        or e.excluded_comporto_days
        for e in (event, *earlier)
    )
    return (f"{ccnl.meta.ccnl_id}/{THERAPY_VARIANT}",) if reduced and stated else ()
