"""Current-year income facts for tests that need the year beyond the run.

A run with a dependent who gives right to an art. 12 TUIR deduction needs
the reddito complessivo of the year: without it the result has a
``missing_fact`` blocker on ``current_year``.  A run whose INPS rules carry
a massimale or a 1% threshold needs the INPS base of the other employments
of the year: without it the result has a ``missing_fact`` blocker on
``other_employment_inps_base``.  Tests about another subject state that the
employment is the only one of the year.
"""

from __future__ import annotations

from datetime import date

from italian_payroll_engine.inputs import CurrentYearTaxFacts

__all__ = ["employment_only"]


def employment_only(year: int = 2026) -> CurrentYearTaxFacts:
    """Return the facts of a worker with no income beyond this employment.

    Returns:
        Zero other income of ``year``, declared on 1 January.
    """
    return CurrentYearTaxFacts.employment_only(year, date(year, 1, 1))
