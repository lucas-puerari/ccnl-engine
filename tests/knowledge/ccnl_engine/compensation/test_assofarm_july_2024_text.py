"""Assofarm CCNL 2022-2024, Allegato B (PDF p. 44): the pay of 1 July 2024.

The column "Retribuzione Base al 01.07.2024", read on the page image.  Level
1C prints 2,266.38, a cent above 2,250.26 + 16.11: the printed pay governs,
and the renewal of 15 September 2026 (PDF p. 21) starts from the same
2,266.38 at 31 December 2024.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl


@pytest.mark.parametrize("day", [date(2024, 7, 1), date(2026, 9, 30)])
def test_level_1c_has_the_printed_pay(day: date) -> None:
    """2,266.38 for level 1C until the renewal."""
    levels = load_ccnl("farmacie-municipalizzate-assofarm").levels
    pay = {lv.code: lv.base_salary.value_at(day) for lv in levels}

    assert pay["1C"] == Decimal("2266.38")
