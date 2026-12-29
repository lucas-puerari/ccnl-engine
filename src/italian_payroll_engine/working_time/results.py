"""What a work-time event is paid with, once the CCNL has filled it in."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.working_time.tfr.rules import TfrShare

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )
    from italian_payroll_engine.event.facade import (
        AbsenceEvent,
        HolidayWorkEvent,
        NightShiftEvent,
        OvertimeEvent,
        ShiftWorkEvent,
    )

__all__ = ["TimeWorkEvent", "WorkResolution"]

type TimeWorkEvent = (
    OvertimeEvent | NightShiftEvent | HolidayWorkEvent | ShiftWorkEvent | AbsenceEvent
)


@dataclass(frozen=True)
class WorkResolution:
    """A work-time event with every value it is paid with.

    Attributes:
        event: The event as paid: its rate, multiplier or amount filled in.
        decisions: Engine decisions of the derived values.
        issues: Issues the derived values raise.
        limitations: Limitations of the CCNL the event's pay carries.
        apart: Pay of the hours themselves a supplement band pays on top of
            the monthly pay (public holiday work), apart from the supplement.
        tfr: The pay of the event, ``apart`` included, by its place in the
            TFR base; empty for an absence.
        ordinary_tax: Whether the band pays an allowance outside the
            work-time substitute tax (``SupplementBand.ordinary_tax``).
    """

    event: TimeWorkEvent
    decisions: tuple[CalculationDecision, ...] = ()
    issues: tuple[CalculationIssue, ...] = field(default=())
    limitations: tuple[str, ...] = ()
    apart: Decimal = Decimal(0)
    tfr: TfrShare = field(default_factory=TfrShare)
    ordinary_tax: bool = False
