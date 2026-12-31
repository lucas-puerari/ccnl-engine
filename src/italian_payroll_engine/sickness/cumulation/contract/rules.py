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
    from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
    from italian_payroll_engine.sickness.integration.contract.rounded.models import (
        RoundedTermPay,
    )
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
    rounded = cumulation.fixed_term_rounded_pay
    paid = cumulation.fixed_term_paid_period
<<<<<<< HEAD
    if terms.rules is not None and (
        rounded is not None or (paid and paid.scale_by_contract)
    ):
        return _contract_facts_issue(terms.rules.worker, rounded=rounded)
=======
    if (
        paid is not None
        and (paid.scale_by_contract or paid.term_caps_protection)
        and terms.rules is not None
    ):
        return _contract_facts_issue(terms.rules.worker)
>>>>>>> feature/registers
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


def _contract_facts_issue(
    worker: SicknessWorker, *, rounded: RoundedTermPay | None = None
) -> tuple[CalculationIssue, ...]:
    """Flag an unknown fixed-term pay scale or expiry.

    Returns:
        The missing-fact issue when either part of the treatment is unknown.
    """
    if rounded is not None:
        if rounded.months(worker) is not None:
            return ()
    elif worker.contract_days() is not None and worker.protection_ends_on() is not None:
        return ()
    return (
        CalculationIssue(
            CONTRACT_MONTHS_UNKNOWN,
            "State the fixed-term start and expiry or its start and planned months "
            "to bound sick pay and job protection.",
            CalculationStatus.PROVISIONAL,
            fact="planned_months",
            capability="sickness",
        ),
    )
