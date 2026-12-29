"""The months of apprenticeship a competence month counts.

A caller states the months elapsed at a day (``Apprentice.months_as_of``):
the apprenticeship advances one month each competence month after it, so
the percentage of the minimo and the employer rate of each run follow the
months completed (Cooperative sociali C2 hired on 1 January 2026: nine
months in October, the 90% band of the 18-month track).
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.employment.apprentice.inputs import Apprentice

__all__ = ["on_month"]


def on_month(contract: Apprentice, year: int, month: int) -> Apprentice:
    """Return ``contract`` with the months elapsed in ``month`` of ``year``.

    Returns:
        ``contract`` with ``months_elapsed`` plus the months from the month
        of ``months_as_of`` to the competence month, never below the months
        stated, and no ``months_as_of`` left to count again; ``contract``
        unchanged without ``months_as_of``.
    """
    as_of = contract.months_as_of
    if as_of is None:
        return contract
    advance = max(0, (year - as_of.year) * 12 + month - as_of.month)
    return replace(
        contract,
        months_elapsed=contract.months_elapsed + advance,
        months_as_of=None,
    )
