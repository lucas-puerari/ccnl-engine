"""The months a clause sets by the role of a worker hired under a plan."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping
    from collections.abc import Set as AbstractSet

__all__ = ["plan_months"]


def plan_months(
    months: Mapping[str, int], roles: AbstractSet[str] | None
) -> int | None:
    """Return the months of the role a worker holds.

    Returns:
        The fewest of the roles held, the worker's better treatment; ``None``
        when none of them is in ``months`` or no role is stated.
    """
    held = [months[role] for role in roles or () if role in months]
    return min(held, default=None)
