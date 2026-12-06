"""The limitation path of a provincial allowance owed per hour worked.

An element of ``worked_hours_only`` (CCRL Veneto panificazione, ERT "per
le ore effettivamente lavorate") is paid as its monthly amount, reduced
like the base salary by the part-time fraction and an unpaid absence.  A
month with a paid absence or leave (ferie, permits, sickness, a leave the
INPS pays) keeps it whole or in the daily quota of the absence, where the
clause pays it for the hours worked and the absences it names: the run
traverses ``<ccnl id>/territorial_worked_hours``, a limitation only the
CCNLs that declare it report.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.absence.inputs import AbsenceEvent, SickLeaveEvent
from ccnl_engine.absence.insured.extraordinary.inputs import ExtraordinaryLeaveEvent
from ccnl_engine.absence.insured.inputs import (
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    WorkInjuryEvent,
)
from ccnl_engine.absence.insured.parental.hourly.inputs import (
    HourlyParentalLeaveEvent,
)
from ccnl_engine.absence.insured.parental.inputs import ParentalLeaveEvent
from ccnl_engine.absence.insured.permit.inputs import DisabilityPermitEvent
from ccnl_engine.absence.insured.rest.inputs import NursingRestEvent
from ccnl_engine.leave.flexibility.inputs import FlexibilityWeekEvent
from ccnl_engine.leave.inputs import LeaveTakenEvent
from ccnl_engine.sickness.models import SicknessEpisode
from ccnl_engine.territorial.rules import table_for

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

__all__ = ["WORKED_HOURS_VARIANT", "worked_hours_paths"]

#: Variant of the limitation a CCNL declares for its per-hour allowances.
WORKED_HOURS_VARIANT = "territorial_worked_hours"
#: Events of time not worked: an absence, a sickness, a leave or a permit.
_NOT_WORKED = (
    AbsenceEvent,
    SickLeaveEvent,
    SicknessEpisode,
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    ParentalLeaveEvent,
    HourlyParentalLeaveEvent,
    DisabilityPermitEvent,
    NursingRestEvent,
    ExtraordinaryLeaveEvent,
    WorkInjuryEvent,
    LeaveTakenEvent,
    FlexibilityWeekEvent,
)


def worked_hours_paths(ctx: RunContext) -> frozenset[str]:
    """Return the path of a per-hour allowance paid in a month with absences.

    Returns:
        ``<ccnl id>/territorial_worked_hours`` when the run pays an element
        of ``worked_hours_only`` of the table of its work province and has
        an event of time not worked; else nothing.
    """
    ccnl = ctx.contract.ccnl
    family, province = ccnl.meta.territorial_family, ctx.request.work_province
    if family is None or province is None:
        return frozenset()
    if not any(isinstance(event, _NOT_WORKED) for event in ctx.request.events):
        return frozenset()
    table = table_for(ctx.repo.load_territorial_tables(family), province)
    if table is None:
        return frozenset()
    paid = {allowance.code for allowance in ctx.contract.level.fixed_allowances}
    if not any(e.worked_hours_only and e.code in paid for e in table.elements):
        return frozenset()
    return frozenset({f"{ccnl.meta.ccnl_id}/{WORKED_HOURS_VARIANT}"})
