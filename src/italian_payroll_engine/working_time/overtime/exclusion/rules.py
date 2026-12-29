"""Overtime a CCNL pays to everybody but the workers of a role.

Metalmeccanico artigianato art. 22 leaves the workers with "funzioni direttive"
out of the overtime and gives them a monthly allowance in its place.  Commercio
art. 149 owes "alcun compenso speciale" to the managers of a firm or of a
department, but the maggiorazione alone of the Sunday hours.  When the roles of
the worker are not stated, the overtime is paid as that of a worker without the
role, with a notice.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.working_time.models import WorkKind

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import OvertimeEvent
    from italian_payroll_engine.working_time.models import OvertimeBand
    from italian_payroll_engine.working_time.overtime.policies import (
        CCNLOvertimeBands,
        OvertimeRate,
    )

__all__ = ["ROLE_EXCLUSION_UNKNOWN", "role_exclusion_notices", "role_exclusions"]

ROLE_EXCLUSION_UNKNOWN = "overtime_role_exclusion_unknown"


def role_exclusions(bands: tuple[OvertimeBand, ...]) -> tuple[OvertimeBand, ...]:
    """Return the bands of a role that do not pay it the hour.

    Returns:
        The bands naming a role whose hour is not paid, with a premium
        alone or with nothing.
    """
    return tuple(b for b in bands if b.role is not None and not b.hour_paid)


def role_exclusion_notices(
    event: OvertimeEvent, rate: OvertimeRate, bands: CCNLOvertimeBands
) -> tuple[CalculationIssue, ...]:
    """Return the notice of overtime paid to a worker who may have none.

    Returns:
        A provisional, non-blocking issue when the CCNL does not pay the hour
        of the event's kind to a role and the roles are not stated, the kind
        being that of the band applied when the CCNL has none for the event (a
        Saturday paid as a weekday); none for a caller multiplier.
    """
    band = rate.derived_band
    if band is None:
        return ()
    kind = WorkKind(event.kind.value)
    kinds = {kind} if kind in band.applies_to_kinds else set(band.applies_to_kinds)
    roles = sorted({
        str(b.role)
        for b in bands.unstated_exclusions
        if kinds.intersection(b.applies_to_kinds)
    })
    if not roles:
        return ()
    return (
        CalculationIssue(
            ROLE_EXCLUSION_UNKNOWN,
            f"overtime on {event.event_date.isoformat()} paid at {rate.multiplier} "
            f"({band.code}), as that of a worker without the role "
            f"{', '.join(roles)}, to which the CCNL pays less; state "
            "Employment.roles (an empty set for none)",
            CalculationStatus.PROVISIONAL,
            source=None if band.provenance is None else band.provenance.location,
            fact="roles",
            capability="overtime",
            blocks=False,
        ),
    )
