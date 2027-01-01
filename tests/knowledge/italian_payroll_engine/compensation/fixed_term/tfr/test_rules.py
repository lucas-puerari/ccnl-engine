"""The TFR of the regular nights and holidays of a fixed-term farm worker.

Art. 58: 10% for the hours 'di lavoro non ordinario, svolto a titolo non
occasionale'.  Area 2 agricoli: 1,330.25 / 169 = 7.871302 an hour.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    NightShiftEvent,
)
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    otd_run,
    posted,
)

D = Decimal
_DAY = date(2026, 3, 10)


@pytest.mark.census("operai-agricoli-florovivaisti")
def test_the_tfr_of_a_month_with_regular_nights() -> None:
    """100 hours, 40 of them at night: 67.93 and 4.31 more."""
    night = NightShiftEvent(_DAY, hours=D(40), regular=True)
    assert posted(otd_run("100"))["tfr"] == D("67.93")
    assert posted(otd_run("100", night))["tfr"] == D("72.24")
