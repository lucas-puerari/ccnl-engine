"""Hours of annual rest the shifts of a run absorb."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.event.facade import ShiftWorkEvent

if TYPE_CHECKING:
    from collections.abc import Iterable

    from italian_payroll_engine.compensation.hourly.absorption.models import (
        ShiftAbsorption,
    )

__all__ = ["absorbed_hours"]

_ZERO = Decimal(0)
_WEEKS = 52


def absorbed_hours(
    clause: ShiftAbsorption | None,
    events: Iterable[object],
    roles: frozenset[str] | None,
) -> Decimal:
    """Return the hours of rest absorbed by the shifts of ``events``.

    Returns:
        A fifty-second of the yearly hours for each week of the shifts the
        events state, a part of a week in proportion; 0 without the clause or
        for a worker without its role.
    """
    if clause is None or clause.role not in (roles or ()):
        return _ZERO
    hours = sum(
        (e.hours or _ZERO for e in events if isinstance(e, ShiftWorkEvent)), _ZERO
    )
    return clause.yearly_hours * hours / (_WEEKS * clause.weekly_hours)
