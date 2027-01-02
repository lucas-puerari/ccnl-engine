"""Private pharmacies, the pay of an apprentice: Allegato II, points C and M.

CCNL of 7 September 2021, PDF pp. 38-39: two levels below in the first twelve months
and one below after them for the fourth level; the farmacista collaboratore is at
level 1 from the first day, without the indennità of the quadri.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.builders_pharmacy import (
    BOTH,
    RURAL,
    URBAN,
    pharmacist,
    pharmacy_run,
)


@pytest.mark.parametrize(
    ("ccnl", "level", "hired", "month", "gross"),
    [
        pytest.param(URBAN, "4", date(2025, 9, 1), 7, "1327.25", marks=BOTH[0]),
        pytest.param(URBAN, "4", date(2025, 3, 1), 13, "1421.37", marks=BOTH[0]),
        pytest.param(URBAN, "1", date(2025, 9, 1), 7, "1969.97", marks=BOTH[0]),
        pytest.param(RURAL, "4", date(2025, 9, 1), 7, "1294.93", marks=BOTH[1]),
        pytest.param(RURAL, "4", date(2025, 3, 1), 13, "1385.41", marks=BOTH[1]),
        pytest.param(RURAL, "1", date(2025, 9, 1), 7, "1912.80", marks=BOTH[1]),
    ],
    ids=[
        f"{ccnl}-{case}"
        for ccnl in (URBAN, RURAL)
        for case in ("first-year", "second-year", "pharmacist")
    ],
)
def test_the_apprentice_has_the_total_of_a_lower_level(
    ccnl: str, level: str, hired: date, month: int, gross: str
) -> None:
    """The TOTALE of level 6 for a year, then of level 5 (pp. 57 and 58)."""
    worker = replace(pharmacist(ccnl, level, hired), contract_type=Apprentice(month))

    assert pharmacy_run(worker, 3).period_gross == Decimal(gross)
