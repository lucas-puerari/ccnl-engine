"""The prior normal net month as a contractual sick-pay comparator."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.sickness.models import SicknessEpisode
    from italian_payroll_engine.sickness.term.rules import SicknessTerms


def historical_gross(episode: SicknessEpisode, terms: SicknessTerms) -> Decimal | None:
    """Convert the historical net comparator to a current contribution gross.

    Returns:
        The historical gross equivalent, or no override to the current wage.
    """
    net = episode.prior_normal_net_monthly_pay
    if (
        terms.rules is None
        or terms.rules.ccnl.prior_net_pay_provenance is None
        or net is None
    ):
        return None
    return net / (1 - terms.employee_rate)


def comparator_amount(
    base: Decimal, monthly: Decimal | None, fraction: Decimal
) -> Decimal:
    """Return the payroll quota at the historical amount when it is known.

    Returns:
        The comparator only; the deduction and insurer base remain unchanged.
    """
    return base if monthly is None else monthly * fraction


def historical_pay_issues(
    episode: SicknessEpisode, terms: SicknessTerms
) -> tuple[CalculationIssue, ...]:
    """Report when the worker's current wage replaces the required comparator.

    Returns:
        A notice for a missing previous month's net wage where required.
    """
    if (
        terms.rules is None
        or terms.rules.ccnl.prior_net_pay_provenance is None
        or episode.prior_normal_net_monthly_pay is not None
    ):
        return ()
    return (
        CalculationIssue(
            code="sickness_historical_wage_unknown",
            message="The current normal wage stands in for the preceding month's "
            "normal net pay; state prior_normal_net_monthly_pay.",
            status=CalculationStatus.PROVISIONAL,
            fact="prior_normal_net_monthly_pay",
            capability="sickness",
            cause=IssueCause.FACT,
        ),
    )
