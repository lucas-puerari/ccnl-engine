"""Notice of a tier paid although its clause leaves out a case.

Metalmeccanico art. 7 pays 50% past two Saturday hours, except to those
"richiest[e] da esigenze di riparazione e manutenzione".  No event states that
case: the tier is paid, the worker-favourable reading, and the run says so.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from ccnl_engine.event.facade import OvertimeEvent
    from ccnl_engine.working_time.overtime.policies import OvertimeRate

TIER_EXCEPTION = "overtime_tier_exception_not_checked"


def exception_notices(
    event: OvertimeEvent, rate: OvertimeRate
) -> tuple[CalculationIssue, ...]:
    """Return a notice for each tier paid whose clause leaves out a case.

    Returns:
        One final, non-blocking issue for each slice of ``rate`` at a band
        with an ``exception``; none for a caller multiplier.
    """
    return tuple(
        CalculationIssue(
            TIER_EXCEPTION,
            f"overtime on {event.event_date.isoformat()}: {hours}h paid at "
            f"{1 + supplement} ({band.code}), which the clause does not pay to: "
            f"{band.exception}; pass an explicit multiplier in that case",
            CalculationStatus.FINAL,
            source=None if band.provenance is None else band.provenance.location,
            capability="overtime",
            cause=IssueCause.CONDITION,
            blocks=False,
        )
        for band, supplement, hours in rate.slices
        if band.exception is not None
    )
