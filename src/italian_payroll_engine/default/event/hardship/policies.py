"""Defaults of the fields of the hours in hardship and of the piecework.

:class:`~italian_payroll_engine.events.HardshipWorkEvent` and
:class:`~italian_payroll_engine.events.PieceworkEvent`.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.default.models import absence_is_fact

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.default.models import FieldDefault

__all__ = ["HARDSHIP_DEFAULTS"]

#: Classification of each defaulted field of the two events.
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
    "PieceworkEvent.guarantee": absence_is_fact(
        "the hours are of settled tariffs, paid at least the CCNL minimum"
    ),
    "PieceworkEvent.average_profit": absence_is_fact(
        "read only with a guaranteed share of it, which without it is refused"
    ),
    "PieceworkEvent.already_paid": absence_is_fact(
        "the event holds the work of its period alone, with no advance to take off"
    ),
}
