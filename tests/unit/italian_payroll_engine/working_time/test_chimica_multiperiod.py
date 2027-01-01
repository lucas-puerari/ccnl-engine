"""Chimica art. 8 E and art. 9 punti 1 and 9 on the hourly base of E2.

March 2026, E2: 1981.14 / 175 = 11.3208 an hour.  The multi-period hours
beyond the 8th or on Saturday are already paid: 10% only; the excess
hours 5%; a rested hour keeps the whole premium (art. 8 E 2).
"""

from __future__ import annotations

from italian_payroll_engine.catalog.loaders import load_ccnl


def test_the_premio_presenza_is_gone() -> None:
    """Renewal of 2015, p. 9: art. 8 G abolished from 31/12/2016: no band."""
    work = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert work is not None
    assert work.time_supplements is not None
    codes = {b.code for b in work.time_supplements.overtime_bands}
    assert not any("PRESENZA" in code for code in codes)
