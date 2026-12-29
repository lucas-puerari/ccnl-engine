"""The facts a sickness episode lacks."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.sickness.hospital.rules import dependants_issue
from italian_payroll_engine.sickness.seasonal.rules import payer_notice

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.sickness.day.models import SickPayRules
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.pay.handlers import EpisodePay

__all__ = [
    "AGRICULTURAL_DAYS_UNKNOWN",
    "PRIOR_WORK_UNKNOWN",
    "fixed_term_fact",
    "payer_issues",
]

#: A fixed-term episode does not state the days of work before it.
PRIOR_WORK_UNKNOWN = "sickness_fixed_term_prior_work_unknown"
#: An operaio agricolo a tempo determinato does not state the elenchi days.
AGRICULTURAL_DAYS_UNKNOWN = "sickness_agricultural_days_unknown"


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
    paid = (
        rules.ccnl.cumulation is not None
        and rules.ccnl.cumulation.fixed_term_paid_period is not None
    )
    uncertain = (
        "only the minimum paid days are counted meanwhile"
        if paid
        else "the days are paid without that limit"
    )
    return (
        PRIOR_WORK_UNKNOWN,
        (
            f"{name}: a fixed-term contract pays sickness for no more days than "
            "those of work in the 12 months before (D.L. 463/1983 art. 5); state "
            f"prior_worked_days, {uncertain}"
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
