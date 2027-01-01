"""Holidays on a Sunday of the operai agricoli and florovivaisti, Area2.

Art. 41: up to 2026 the national holidays of the law and 4 November,
celebrated on the first Sunday of November, with 4 October, which note 1
of the article calls national from 2026; from 1 January 2027 the
festività infrasettimanali too.  Art. 42: the florovivaisti have every
listed holiday on a Sunday.  1398.09 / 26 = 53.77 a day; a florovivaista
is paid 8.50259 x 169 = 1436.94 a month (art. 50), 55.27 a day.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")


def test_the_added_holidays_start_on_their_day() -> None:
    """The clause pays 15 August from 2027 only."""
    rules = load_ccnl("operai-agricoli-florovivaisti").work_rules
    assert rules is not None
    clause = rules.sunday_holidays
    assert clause is not None
    assert "08-15" not in clause.holidays_on(date(2026, 12, 31))
    assert "08-15" in clause.holidays_on(date(2027, 1, 1))
