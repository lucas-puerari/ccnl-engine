"""Validate incompatible claims on days in formal agile work."""

from __future__ import annotations

from typing import TYPE_CHECKING, TypeGuard

from italian_payroll_engine.compensation.hardship.inputs import HardshipWorkEvent
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.inputs import OvertimeEvent
from italian_payroll_engine.working_time.separate.inputs import (
    SeparateWorkEvent,
    SeparateWorkKind,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
    from italian_payroll_engine.event.types import WorkEvent


def _restricted_claim(
    event: WorkEvent,
) -> TypeGuard[
    TravelAllowanceEvent | SeparateWorkEvent | OvertimeEvent | HardshipWorkEvent
]:
    """Return whether the event is overtime, hardship, risk or travel.

    Returns:
        Whether the claim is for work the clause excludes on agile dates.
    """
    if isinstance(event, TravelAllowanceEvent):
        return not event.not_travelled
    if isinstance(event, SeparateWorkEvent):
        return event.kind is SeparateWorkKind.DETACHED_OVERTIME
    return isinstance(event, OvertimeEvent | HardshipWorkEvent)


def check_agile_claims(
    rules: CCNLWorkRules | None,
    days: tuple[date, ...],
    events: tuple[WorkEvent, ...],
) -> None:
    """Refuse contradictory dated facts before pricing a claim.

    A travel block is only attributed to a date, so no chronological
    sequence is inferred from its count. The caller splits it when this
    month's agile dates make day-level checking necessary.

    Raises:
        InvalidInputError: When a restricted claim occurs on an agile day
            or a travel block in such a month does not identify each day.
    """
    if not days or rules is None or rules.agile_claim_exclusions is None:
        return
    agile = frozenset(days)
    for event in events:
        if not _restricted_claim(event):
            continue
        if isinstance(event, TravelAllowanceEvent) and event.days > 1:
            msg = "split travel into daily claims in a month with agile work"
        elif event.event_date in agile:
            msg = (
                f"{type(event).__name__} is incompatible with agile work "
                f"on {event.event_date}"
            )
        else:
            continue
        raise InvalidInputError(msg, field="PeriodFacts.events", feature="agile_work")
