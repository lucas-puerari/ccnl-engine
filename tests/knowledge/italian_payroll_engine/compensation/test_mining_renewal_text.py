"""Attività minerarie: the renewal of 11 July 2025, from the signed scan.

- Art. 17 (p. 8): "Minimi da 01.12.25 [...] 01.03.26 [...] 01.01.27 [...]
  01.01.28".  Level 5: 2.103,19, then + 20.00 = 2123.19, + 60.00 = 2183.19,
  + 80.00 = 2263.19, + 71.00 = 2334.19 (p. 7 prints the increments).
- Quadri (p. 7): "un aumento relativo alla loro indennità di 20 euro lordi
  mensili"; the renewal of 11 April 2019 (p. 4) had 70 from 1 January 2020:
  90.00 for level 1S, the level of the quadri.
- Previdenza complementare (p. 5): "la quota aziendale è aumentata al 4%
  comprensiva dello 0,2% per la quota di premorienza"; the worker 1.20%
  (Fondenergia, scheda of 24 September 2026), 12 EUR of the employer and 3
  of the worker with the first contribution.  Level 5 in April 2026: 87.33,
  26.20, solidarity 8.73; with the fee 99.33, 29.20, 9.93.  Level 1S,
  3165.31 + 90.00 = 3255.31: 130.21, 39.06, 13.02.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from tests.knowledge.italian_payroll_engine.pension_fund.builders import (
    member_run,
    posted,
    shares,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

_MINING = "attivita-minerarie-assorisorse"
_TABLES = {
    "1S": ("3069.75", "3165.31", "3292.71", "3412.16"),
    "1": ("3021.79", "3113.79", "3236.45", "3345.32"),
    "2": ("2796.26", "2880.70", "2993.30", "3093.22"),
    "3": ("2484.67", "2558.01", "2655.79", "2742.56"),
    "4": ("2249.64", "2314.09", "2400.01", "2476.27"),
    "5": ("2123.19", "2183.19", "2263.19", "2334.19"),
    "6": ("2000.22", "2055.77", "2129.85", "2195.59"),
    "7": ("1873.61", "1924.72", "1992.87", "2053.35"),
    "8": ("1720.19", "1764.64", "1823.90", "1876.49"),
}
_STARTS = (
    date(2025, 12, 1),
    date(2026, 3, 1),
    date(2027, 1, 1),
    date(2028, 1, 1),
)


@pytest.mark.parametrize("level", list(_TABLES))
def test_the_four_tables_of_the_renewal(level: str) -> None:
    """The printed minimo of each level on the first day of each tranche."""
    series = next(
        lv.base_salary for lv in load_ccnl(_MINING).levels if lv.code == level
    )
    assert tuple(series.value_at(day) for day in _STARTS) == tuple(
        Decimal(value) for value in _TABLES[level]
    )


@pytest.mark.census("attivita-minerarie-assorisorse")
@pytest.mark.parametrize(
    ("level", "month", "gross"),
    [
        ("5", 2, "2123.19"),
        ("5", 3, "2183.19"),
        ("8", 3, "1764.64"),
        ("1S", 2, "3159.75"),
        ("1S", 3, "3255.31"),
    ],
    ids=["five_february", "five_march", "eight_march", "quadro_february", "quadro"],
)
def test_the_pay_of_a_month(level: str, month: int, gross: str) -> None:
    """The second tranche from March 2026; 90.00 more for a quadro."""
    result = regular_period(ccnl_id=_MINING, level_code=level, month=month)
    assert result.period_gross == Decimal(gross)


@pytest.mark.census("attivita-minerarie-assorisorse")
def test_fondenergia_on_the_mining_industry() -> None:
    """Joined in March: 12 and 3 EUR in April, the rates alone in May."""
    joined = date(2026, 3, 10)
    five = (_MINING, "5", ("FONDENERGIA", "0.012"))
    assert posted(member_run(*five, 4, joined)) == shares("99.33", "29.20", "9.93")
    assert posted(member_run(*five, 5, joined)) == shares("87.33", "26.20", "8.73")


@pytest.mark.census("attivita-minerarie-assorisorse")
def test_fondenergia_counts_the_function_allowance() -> None:
    """The 90.00 of a quadro are in the TFR pay."""
    quadro = (_MINING, "1S", ("FONDENERGIA", "0.012"))
    result = member_run(*quadro, 5, date(2026, 3, 10))
    assert posted(result) == shares("130.21", "39.06", "13.02")
