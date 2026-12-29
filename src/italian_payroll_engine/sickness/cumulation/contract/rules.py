"""The issue of a fixed-term contract whose length sets its sick pay."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.cumulation.results import CumulationReport
    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.term.rules import SicknessTerms

__all__ = ["CONTRACT_MONTHS_UNKNOWN", "FIXED_TERM", "fixed_term_issues"]

#: The full-pay and comporto days of a fixed-term contract are not scaled.
FIXED_TERM = "sickness_fixed_term_proportion"
#: The CCNL scales them, and the planned length is not stated.
CONTRACT_MONTHS_UNKNOWN = "sickness_contract_months_unknown"
_SHORTEST = 1


def fixed_term_issues(
    episode: SicknessEpisode, report: CumulationReport, terms: SicknessTerms
) -> tuple[CalculationIssue, ...]:
    """Return the issue of the periods of a fixed-term contract.

    Returns:
        A missing fact when the CCNL scales them, the planned length is not
        stated and the sick days pass those of the shortest contract; the
        rule not modelled when the bundle does not say how the CCNL scales
        them; nothing otherwise.
    """
    if not terms.fixed_term:
        return ()
    cumulation = None if terms.rules is None else terms.rules.ccnl.cumulation
    if cumulation is None or not cumulation.scales_term:
        return (
            CalculationIssue(
                code=FIXED_TERM,
                capability="sickness",
                message=(
                    f"sickness episode '{episode.episode_id}': the CCNL scales "
                    "the full-pay and comporto days to the length of a "
                    "fixed-term contract, which is not modelled"
                ),
                status=CalculationStatus.PROVISIONAL,
                cause=IssueCause.RULE,
            ),
        )
    if (
        cumulation.fixed_term_proportion is None
        or terms.rules is None
        or terms.rules.worker.contract_months is not None
    ):
        return ()
    least = cumulation.in_proportion(_SHORTEST).bands[0]
    if (
        report.chain_days <= least.full_pay_days
        and report.window_days <= least.comporto_days
    ):
        return ()
    return (
        CalculationIssue(
            CONTRACT_MONTHS_UNKNOWN,
            f"sickness episode '{episode.episode_id}': the CCNL gives a short "
            "fixed-term contract the full-pay and comporto days in proportion to "
            "its length; state it (FixedTerm.planned_months), the days of a "
            "permanent contract are paid meanwhile",
            CalculationStatus.PROVISIONAL,
            fact="planned_months",
            capability="sickness",
        ),
    )
