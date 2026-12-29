"""Conventional service of an eligible recipient of death indemnities."""

from __future__ import annotations

from calendar import monthrange
from datetime import date

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)


def death_service_shortfall(
    years: int | None,
    started_on: date,
    ended_on: date,
    *,
    permanent: bool,
    probation_until: date | None,
) -> bool:
    """Check whether death precedes the anniversary covered by the clause.

    Returns:
        Whether the minimum is set and the worker qualifies by service.
    """
    if (
        years is None
        or not permanent
        or (probation_until is not None and ended_on <= probation_until)
    ):
        return False
    anniversary = date(
        started_on.year + years,
        started_on.month,
        min(started_on.day, monthrange(started_on.year + years, started_on.month)[1]),
    )
    return ended_on < anniversary


def survivor_unknown(capability: str) -> CalculationIssue:
    """Pay ordinary indemnities until the recipient is identified.

    Returns:
        Nonblocking notice identifying the missing recipient eligibility.
    """
    return CalculationIssue(
        code="death_survivor_eligibility_unknown",
        message=(
            "Ordinary death indemnities paid: state "
            "TerminationTFREvent.eligible_death_survivor for the surviving "
            "spouse or a minor child already cohabiting and dependent"
        ),
        status=CalculationStatus.PROVISIONAL,
        capability=capability,
        cause=IssueCause.CONDITION,
        blocks=False,
    )
