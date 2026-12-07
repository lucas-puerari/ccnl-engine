"""Defaults of the fields of :class:`~ccnl_engine.events.HardshipWorkEvent`."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.default.models import absence_is_fact

if TYPE_CHECKING:
    from collections.abc import Mapping

    from ccnl_engine.default.models import FieldDefault

__all__ = ["HARDSHIP_DEFAULTS"]

#: Classification of each defaulted field of the hours in hardship.
HARDSHIP_DEFAULTS: Mapping[str, FieldDefault] = {
    "HardshipWorkEvent.local_rates": absence_is_fact(
        "no territorially set rate; a condition whose rate the territorial "
        "organisations set (Edilizia Art. 20 B: the gallerie) rejects the "
        "event with a missing fact"
    ),
    "HardshipWorkEvent.dives": absence_is_fact(
        "read only for a day of dives (Art. 20 D: the palombari), which "
        "without it is a missing fact"
    ),
    "HardshipWorkEvent.dive_hours": absence_is_fact(
        "read only for a day of dives, which without it is a missing fact"
    ),
}
