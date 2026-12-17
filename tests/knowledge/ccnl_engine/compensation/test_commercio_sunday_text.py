"""Commercio Confcommercio arts. 156, 157 and 160, Sundays in the 2026 text.

- art. 157 (PDF pp. 184-185): a holiday of the list on a Sunday adds the
  daily quota of the retribuzione di fatto (the monthly pay over 26) to
  the month; 4 November, moved to the first Sunday of November, takes the
  same treatment.  4 October comes from the statutory calendar;
- art. 156 (PDF p. 184): ordinary work on a Sunday at 30%, all-inclusive;
- art. 160 (PDF p. 185): 10% at a motorway fuel station.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl

_WORK = load_ccnl("commercio-confcommercio").work_rules
_DAY = date(2026, 6, 1)


@pytest.mark.census("commercio-confcommercio")
def test_the_holidays_on_a_sunday_of_art_157() -> None:
    """The list of the article, 4 November, and the divisor of 26."""
    assert _WORK is not None
    clause = _WORK.sunday_holidays

    assert clause is not None
    assert set(clause.holidays) == {
        "01-01",
        "01-06",
        "easter_monday",
        "04-25",
        "05-01",
        "06-02",
        "08-15",
        "11-01",
        "11-04",
        "12-08",
        "12-25",
        "12-26",
    }
    assert clause.divisor == Decimal(26)


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("code", "rate"), [("TDS_DOMENICA", "0.30"), ("TDS_DOMENICA_AUTOSTRADE", "0.10")]
)
def test_the_sunday_work_of_arts_156_and_160(code: str, rate: str) -> None:
    """30% on a Sunday, 10% at a motorway fuel station."""
    assert _WORK is not None
    assert _WORK.time_supplements is not None
    bands = _WORK.time_supplements.supplement_bands
    band = next(b for b in bands if b.code == code)

    assert band.rate.value_at(_DAY) == Decimal(rate)
