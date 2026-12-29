"""The tasks entrusted to the worker, as the caller states them."""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal

from italian_payroll_engine.types import FrozenDict
from italian_payroll_engine.validators import reject, require_decimal, require_str

__all__ = ["frozen_tasks"]

_FIELD = "Employment.assigned_tasks"
_FEATURE = "employment_facts"


def frozen_tasks(stated: object) -> FrozenDict[str, Decimal] | None:
    """Return the units of each task as an immutable mapping.

    A value that is not a mapping of non-blank codes to finite ``Decimal``
    units of zero or more is refused with
    :class:`~italian_payroll_engine.errors.InvalidInputError`.

    Returns:
        The units by task code, ``None`` when not stated.
    """
    if stated is None:
        return None
    if not isinstance(stated, Mapping):
        reject(_FIELD, "a mapping of task codes to units", stated, feature=_FEATURE)
    for code, units in stated.items():
        require_str(code, f"{_FIELD} code", feature=_FEATURE, non_blank=True)
        path = f"{_FIELD}[{code!r}]"
        require_decimal(units, path, feature=_FEATURE, minimum=Decimal(0))
    return FrozenDict(stated)
