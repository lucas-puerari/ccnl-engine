"""Overtime a CCNL pays to everybody but the workers of a role.

Metalmeccanico artigianato art. 22 leaves the workers with "funzioni direttive"
out of the overtime and gives them a monthly allowance in its place.  When the
roles of the worker are not stated, the overtime is paid as that of a worker
without the role, with a notice, as the allowance is left out with an issue.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from ccnl_engine.event.facade import OvertimeEvent
    from ccnl_engine.working_time.models import OvertimeBand
    from ccnl_engine.working_time.overtime.policies import (
        CCNLOvertimeBands,
        OvertimeRate,
    )

__all__ = ["ROLE_EXCLUSION_UNKNOWN", "role_exclusion_notices", "role_exclusions"]

ROLE_EXCLUSION_UNKNOWN = "overtime_role_exclusion_unknown"


def role_exclusions(bands: tuple[OvertimeBand, ...]) -> tuple[OvertimeBand, ...]:
    """Return the bands of a role that pay it neither the hour nor a premium.

    Returns:
        The bands naming a role whose hour is not paid and whose rate is
        always zero.
    """
    return tuple(
        b
        for b in bands
        if b.role is not None
        and not b.hour_paid
        and not any(p.value for p in b.rate.periods)
    )


def role_exclusion_notices(
    event: OvertimeEvent, rate: OvertimeRate, bands: CCNLOvertimeBands
) -> tuple[CalculationIssue, ...]:
    """Return the notice of overtime paid to a worker who may have none.

    Returns:
        A provisional, non-blocking issue when the CCNL pays no overtime of
        the event's kind to a role and the roles are not stated; none for a
        caller multiplier.
    """
    band = rate.derived_band
    roles = sorted({
        str(b.role)
        for b in bands.unstated_exclusions
        if event.kind.value in b.applies_to_kinds
    })
    if band is None or not roles:
        return ()
    return (
        CalculationIssue(
            ROLE_EXCLUSION_UNKNOWN,
            f"overtime on {event.event_date.isoformat()} paid at {rate.multiplier} "
            f"({band.code}), as that of a worker without the role "
            f"{', '.join(roles)}, to which the CCNL pays none; state "
            "Employment.roles (an empty set for none)",
            CalculationStatus.PROVISIONAL,
            source=None if band.provenance is None else band.provenance.location,
            fact="roles",
            capability="overtime",
            blocks=False,
        ),
    )
