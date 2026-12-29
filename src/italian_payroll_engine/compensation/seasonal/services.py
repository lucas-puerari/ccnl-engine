"""The issue of a seasonal worker whose territorial rate is not stated.

Turismo arts. 209 and 260 owe a seasonal worker a share of the pay that only
the territorial agreement sets.  The run cannot guess it: it pays none and
says so.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.seasonal.rules import (
    seasonal_business,
    seasonal_engagement,
)
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["SEASONAL_RATE_FACT", "SEASONAL_RATE_UNKNOWN", "seasonal_rate_issue"]

#: Public fact the employer states the rate with.
SEASONAL_RATE_FACT = "seasonal_rate"
#: Code of the issue.
SEASONAL_RATE_UNKNOWN = "seasonal_rate_unknown"


def seasonal_rate_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing-fact issue of the territorial seasonal rate.

    Returns:
        For a worker hired for the season under a CCNL that leaves the rate
        to the territorial agreements, when the employer states none: an
        incomplete issue in a seasonal business, a notice that does not
        block in a business open all year, which owes the supplement only
        in a seaside or climatic place; else ``None``.
    """
    ccnl, request = ctx.contract.ccnl, ctx.request
    rule = ccnl.parameters.seasonal_supplement
    if (
        rule is None
        or request.employer.subsector in rule.excluded_subsectors
        or rule.bands_of(request.employer.subsector)
        or request.employer.seasonal_rate is not None
        or not seasonal_engagement(ccnl, request)
    ):
        return None
    owed = seasonal_business(ccnl, request.employer.options)
    who = "a seasonal business" if owed else "a seaside or climatic place"
    return CalculationIssue(
        code=SEASONAL_RATE_UNKNOWN,
        capability="base_salary",
        message=(
            f"the CCNL owes the staff hired for the season in {who} a "
            "supplement whose rate the territorial agreement sets: the "
            "amounts shown leave it out; state EmployerProfile.seasonal_rate, "
            "zero when no agreement sets one or its amount is stated as a "
            "second-level element"
        ),
        status=CalculationStatus.INCOMPLETE if owed else CalculationStatus.PROVISIONAL,
        fact=SEASONAL_RATE_FACT,
        blocks=owed,
    )
