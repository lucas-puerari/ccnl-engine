"""Defaults of the paternity and the gender-violence leave.

The fields of :class:`~ccnl_engine.events.PaternityLeaveEvent` and
:class:`~ccnl_engine.events.GenderViolenceLeaveEvent`.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.default.models import FactEnforcement, absence_is_fact, requires_fact

if TYPE_CHECKING:
    from collections.abc import Mapping

    from ccnl_engine.default.models import FieldDefault

__all__ = ["LEAVE_DEFAULTS"]

#: Classification of each defaulted field of the two leaves.
LEAVE_DEFAULTS: Mapping[str, FieldDefault] = {
    "PaternityLeaveEvent.paternity_base_pay": requires_fact(
        "paternity_leave",
        "event.paternity_base_pay",
        FactEnforcement.REPORTED,
        "unknown pay of the month before the leave: the indemnity is computed "
        "on the pay of the run, with a missing_fact paternity_base_pay blocker",
    ),
    "GenderViolenceLeaveEvent.violence_base_pay": requires_fact(
        "gender_violence_leave",
        "event.violence_base_pay",
        FactEnforcement.REPORTED,
        "unknown pay of the month before the leave: the indemnity is computed "
        "on the pay of the run, with a missing_fact violence_base_pay blocker",
    ),
    "GenderViolenceLeaveEvent.days": absence_is_fact("no day taken whole"),
    "GenderViolenceLeaveEvent.hours": absence_is_fact("no day taken by the hour"),
    "GenderViolenceLeaveEvent.days_taken_before": absence_is_fact(
        "no day of the same leave taken before within the three years"
    ),
}
