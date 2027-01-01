"""Holidays on the weekly rest day of the Multiservizi ANIP, art. 41.

The festività of letters b) and c) falling on the weekly rest day of art. 40
pay a further daily quota of the global monthly pay; 4 November is paid on
the first Sunday of November.  1 November 2026 is a Sunday.
"""

from __future__ import annotations

from datetime import date

from italian_payroll_engine.catalog.loaders import load_ccnl


def test_the_clause_is_sourced() -> None:
    """Art. 41 lists the religious holidays too, not only the civil ones."""
    rules = load_ccnl("multiservizi-anip").work_rules
    assert rules is not None
    clause = rules.sunday_holidays
    assert clause is not None
    assert {"01-01", "08-15", "12-26", "11-04"} <= clause.holidays_on(date(2026, 1, 1))
