"""The notice of reduced sick days whose rate goes by the dependants."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.results import CumulationReport
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )
    from italian_payroll_engine.sickness.models import SicknessEpisode

__all__ = ["DEPENDANTS_UNSTATED", "dependants_notice"]

#: Days are paid at the reduced rate and the dependants are not counted.
DEPENDANTS_UNSTATED = "sickness_dependants_unstated"


def dependants_notice(
    episode: SicknessEpisode,
    report: CumulationReport,
    cumulation: SicknessCumulation | None,
) -> CalculationIssue | None:
    """Return the notice of reduced days the dependants could raise.

    Returns:
        A notice that does not block, when the CCNL pays more to a worker
        with several dependants, the days are reduced, no step of the band
        sets their rate and ``SicknessEpisode.dependants`` is not stated;
        else ``None``.
    """
    rule = None if cumulation is None else cumulation.dependants_rate
    if rule is None or not report.reduced or episode.dependants is not None:
        return None
    serious = episode.serious_illness is True
    if report.band.step_rate(report.chain_days, serious=serious) is not None:
        return None
    return CalculationIssue(
        code=DEPENDANTS_UNSTATED,
        message=(
            f"sickness episode '{episode.episode_id}': the reduced days are paid "
            f"more with over {rule.more_than} dependants; the ordinary rate is "
            "paid: state SicknessEpisode.dependants"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.FACT,
        fact="dependants",
        capability="sickness",
        blocks=False,
    )
