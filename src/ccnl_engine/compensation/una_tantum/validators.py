"""The notice of an una tantum paid whole to a worker hired in its vacancy.

A clause that names no period and no reduction
(:attr:`~.models.UnaTantum.whole_in_service`) does not state who is owed the
amount in full either: the run pays it whole and says so for a worker the
other reading would pay less.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.compensation.una_tantum.decisions import CAPABILITY
from ccnl_engine.compensation.una_tantum.rules import una_tantum_events
from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

__all__ = ["una_tantum_hire_issue"]


def una_tantum_hire_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of an una tantum whose full amount is not settled.

    Returns:
        A notice that does not block when the run pays a whole una tantum to
        a worker hired from the first day of its vacancy on, ``None``
        otherwise.
    """
    period = ctx.request.employment_period
    events, met = una_tantum_events(ctx.request, ctx.contract.ccnl, ctx.run_kind)
    una = next((u for u in met if u.whole_in_service), None)
    if una is None or period is None or not events:
        return None
    if period.started_on < una.covers_from:
        return None
    return CalculationIssue(
        code="una_tantum_hire_share_unstated",
        capability=CAPABILITY,
        message=(
            f"the una tantum {una.code} is paid whole: the CCNL does not state "
            "who is owed it in full. The other reading pays a worker hired from "
            f"{una.covers_from} on in proportion to the months of service up to "
            f"{una.covers_until}, and nothing to a later hire; check it"
        ),
        status=CalculationStatus.PROVISIONAL,
        source=una.readings.months.location,
        cause=IssueCause.RULE,
        blocks=False,
    )
