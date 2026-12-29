"""Pulizia artigianato: the monthly pay of each level.

- Verbale integrativo of 2 November 2022, p. 4: the "Indennità speciale" of
  every level from November 2022 and from December 2024.
- CCNL of 18 September 2014, p. 22: the same allowance before, 121.55, 103.58,
  99.86, 91.81, 83.73, 78.17 and 71.97 from level 1 to 6.  The renewal adds 5
  euro, then 5 more, at every level: the cross-check of the table.
- CCNL 2014, pp. 8-9: the "indennità di funzione" of 25.82 (50,000 lire) is of
  the quadri, not of the impiegati of level 1; the capisquadra of level 3 Super
  are operai.

By hand, March 2026, hired in January 2020 (three increments):

- level 5: 1,304.97 + 3 x 17.04 + 88.17 = 1,444.26;
- level 1: 1,662.00 + 3 x 30.47 + 131.55 = 1,884.96, and 25.82 to a quadro;
- level 3 Super: 1,476.67 + 3 x 23.76 + 109.86 = 1,657.81, 63.7619 a day.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("pulizia-artigianato-confartigianato")

_ID = "pulizia-artigianato-confartigianato"
_BEFORE = {
    "1": "121.55",
    "2": "103.58",
    "3S": "99.86",
    "3": "91.81",
    "4": "83.73",
    "5": "78.17",
    "6": "71.97",
}


def _special(level: str, day: date) -> Decimal:
    allowance = next(
        a
        for a in load_ccnl(_ID).level_by_code(level).fixed_allowances
        if a.code == "IND_SPECIALE"
    )
    return allowance.monthly.value_at(day)


@pytest.mark.parametrize(
    ("level", "first", "second"),
    [
        ("1", "126.55", "131.55"),
        ("2", "108.58", "113.58"),
        ("3S", "104.86", "109.86"),
        ("3", "96.81", "101.81"),
        ("4", "88.73", "93.73"),
        ("5", "83.17", "88.17"),
        ("6", "76.97", "81.97"),
    ],
)
def test_the_special_allowance_of_each_level(
    level: str, first: str, second: str
) -> None:
    """The printed table, 5 and 10 euro above that of 2014 at every level."""
    amounts_of = [
        _special(level, day)
        for day in (date(2022, 11, 1), date(2024, 11, 30), date(2024, 12, 1))
    ]

    assert amounts_of == [Decimal(first), Decimal(first), Decimal(second)]
    before = Decimal(_BEFORE[level])
    assert [a - before for a in amounts_of[1:]] == [Decimal(5), Decimal(10)]


@pytest.mark.parametrize(
    ("category", "gross", "paid"),
    [
        (WorkerCategory.QUADRO, "1910.78", [Decimal("25.82")]),
        (WorkerCategory.IMPIEGATO, "1884.96", []),
    ],
    ids=["quadro", "impiegato"],
)
def test_the_function_allowance_of_the_quadri(
    category: WorkerCategory, gross: str, paid: list[Decimal]
) -> None:
    """25.82 a month beside level 1, for the quadri alone."""
    result = commercio_run(ccnl_id=_ID, level_code="1", category=category)

    assert result.period_gross == Decimal(gross)
    assert amounts(result, "allowance_IND_FUN") == paid


def test_the_capisquadra_are_operai() -> None:
    """Twelve days of illness from 9 March: INPS pays eight at half a day.

    63.7619 x 50% x 8 = 255.05: INPS pays no impiegato of craft.  The employer
    owes the 2.22% of sickness on the operai beside the other contributions.
    """
    ill = SicknessEpisode("s", date(2026, 3, 9), date(2026, 3, 20))
    result = commercio_run(ill, ccnl_id=_ID, level_code="3S")

    assert amounts(result, "2026-03-regular_evt0_inps") == [Decimal("255.05")]
    rates = {c.name: c.rate for c in result.contribution_breakdown.components}
    office = commercio_run(ccnl_id=_ID, level_code="2").contribution_breakdown
    theirs = {c.name: c.rate for c in office.components}
    extra = rates["non_ivs_employer"] - theirs["non_ivs_employer"]
    assert extra == Decimal("0.0222")
