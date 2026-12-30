"""The months of apprenticeship a competence month counts.

Count service completed at the start of the competence month for pay
bands and employer rates. Training can end inside the month, so completion
also needs the count at its end.
"""

from __future__ import annotations

from calendar import monthrange
from dataclasses import replace
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.employment.apprentice.inputs import Apprentice

__all__ = ["on_month"]


def on_month(
    contract: Apprentice, year: int, month: int, hired_on: date | None = None
) -> Apprentice:
    """Return ``contract`` with the months elapsed in ``month`` of ``year``.

    Returns:
        The stated count plus the hire anniversaries reached by the first
        of the competence month. If the hire is unknown, the anchor supplies
        the anniversary day. Without an anchor, return the contract unchanged.
    """
    as_of = contract.months_as_of
    if as_of is None:
        return contract
    hire_day = (hired_on or as_of).day
    anchor_day = min(hire_day, monthrange(as_of.year, as_of.month)[1])
    months = (year - as_of.year) * 12 + month - as_of.month
    anchor_before_anniversary = as_of.day < anchor_day
    at_start = max(0, months - int(hire_day > 1 and not anchor_before_anniversary))
    at_end = max(0, months + int(anchor_before_anniversary))
    resolved = replace(
        contract, months_elapsed=contract.months_elapsed + at_start, months_as_of=None
    )
    # This is derived state, not an accepted constructor or codec input.
    object.__setattr__(resolved, "month_end_advance", at_end - at_start)  # noqa: PLC2801
    return resolved
