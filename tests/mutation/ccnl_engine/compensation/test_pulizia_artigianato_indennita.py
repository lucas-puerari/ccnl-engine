"""Hand oracle for Pulizia artigianato: tabellare 2022-2024 and art. 37, 62.

Level 3 Super: 1 March 2017 1.295,62, 31 December 2025 1.431,41, so the
2022 increase is 135,79 = 120 x 1,131583.  From 1 November 2022 it adds
60/120 of it: 1.295,62 + 67,90 = 1.363,52.  Indennità speciale 2014 99,86
plus 5 x 1,131583 = 5,66: 105,52; from December 2024 plus 11,32: 111,18.
Level 6 (ratio 0,963333) keeps the 5 euro of level 5: 71,97 + 5 = 76,97.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.element.rules import _level_chain
from ccnl_engine.compensation.element.types import MonthlyPayChain

_CCNL = load_ccnl("pulizia-artigianato-confartigianato")


def _chain(
    level: str, day: date, roles: frozenset[str] = frozenset()
) -> MonthlyPayChain:
    return _level_chain(
        _CCNL, _CCNL.level_by_code(level), 0, roles, day, is_apprentice=False
    )


@pytest.mark.census("pulizia-artigianato-confartigianato")
@pytest.mark.parametrize(
    ("level", "day", "base", "special"),
    [
        ("3S", date(2022, 11, 1), "1363.52", "105.52"),
        ("3S", date(2023, 7, 1), "1397.46", "105.52"),
        ("3S", date(2024, 7, 1), "1420.09", "105.52"),
        ("3S", date(2025, 3, 1), "1431.41", "111.18"),
        ("5", date(2023, 7, 1), "1234.97", "83.17"),
        ("5", date(2025, 3, 1), "1264.97", "88.17"),
        ("1", date(2022, 11, 1), "1534.64", "127.92"),
        ("6", date(2022, 11, 1), "1160.74", "76.97"),
        ("6", date(2025, 3, 1), "1218.54", "81.97"),
    ],
)
def test_tabellare_and_special_allowance(
    level: str, day: date, base: str, special: str
) -> None:
    """The reparametrised tranches and the indennità speciale of every level."""
    chain = _chain(level, day)
    paid = {a.code: amount for a, amount in chain.allowances}
    assert (chain.base, paid["IND_SPECIALE"]) == (Decimal(base), Decimal(special))


def test_cash_and_collection_roles() -> None:
    """Level 5, March 2025: 3% and 5% of 1.264,97, to the role holders only."""
    paid = {
        a.code: amount
        for a, amount in _chain(
            "5", date(2025, 3, 1), frozenset({"maneggio_denaro", "riscossione"})
        ).allowances
    }
    assert (paid["CASH_HANDLING"], paid["COLLECTION"]) == (
        Decimal("37.95"),
        Decimal("63.25"),
    )
    plain = {a.code for a, _ in _chain("5", date(2025, 3, 1)).allowances}
    assert not {"CASH_HANDLING", "COLLECTION"} & plain


def test_special_allowance_terms() -> None:
    """Out of the tredicesima, whole for apprentices, premiums on the tabellare."""
    special = next(
        a for a in _CCNL.level_by_code("4").fixed_allowances if a.code == "IND_SPECIALE"
    )
    assert special.months_per_year == 12
    assert not special.apprenticeship_pct_relevant
    work = _CCNL.work_rules
    assert work is not None
    supplements = work.time_supplements
    assert supplements is not None
    assert {b.premium_base for b in supplements.overtime_bands} == {"minimo_tabellare"}
    assert {b.base for b in supplements.supplement_bands} == {"minimo_tabellare"}
