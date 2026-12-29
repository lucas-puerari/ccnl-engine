"""Issues every insured absence shares: no CCNL treatment, no daily quota."""

from __future__ import annotations

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.event.handlers import EventEffect

__all__ = ["NOT_MODELLED", "no_quota", "not_modelled"]

#: Issue of an absence whose CCNL treatment the bundle does not hold.
NOT_MODELLED = "insured_absence_ccnl_not_modelled"


def not_modelled(capability: str) -> CalculationIssue:
    """Return the issue of an absence without the CCNL treatment.

    Returns:
        A provisional issue of ``capability``.
    """
    return CalculationIssue(
        code=NOT_MODELLED,
        message=(
            "the bundle holds no CCNL treatment of this absence: the run pays "
            "the statutory amounts only, without the CCNL top-up"
        ),
        status=CalculationStatus.PROVISIONAL,
        capability=capability,
        cause=IssueCause.RULE,
    )


def no_quota(capability: str) -> EventEffect:
    """Return the effect of an absence the CCNL has no daily quota for.

    Returns:
        No item, and the issue that says so.
    """
    return EventEffect(
        issues=[
            CalculationIssue(
                code="insured_absence_without_daily_quota",
                message=(
                    "the CCNL has no daily quota the days of the absence are "
                    "deducted with: nothing is posted"
                ),
                status=CalculationStatus.INCOMPLETE,
                capability=capability,
                cause=IssueCause.RULE,
            )
        ]
    )
