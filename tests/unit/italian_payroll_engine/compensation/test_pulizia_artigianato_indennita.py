"""Pulizia artigianato: tabellare 2022-2024 and arts. 37 and 62.

Verbale integrativo of 2 November 2022, pp. 1-4, which prints the amounts of
every level.  Level 3 Super: the minimum of 1 March 2017 is 1.295,62 and the
first tranche brings it to 1.363,51; the special allowance is 104,86, then
109,86 from December 2024, 5 and 10 euro above the 99,86 of 2014.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.rules import _level_chain
from italian_payroll_engine.compensation.element.types import MonthlyPayChain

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
        ("3S", date(2022, 11, 1), "1363.51", "104.86"),
        ("3S", date(2023, 7, 1), "1397.46", "104.86"),
        ("3S", date(2024, 7, 1), "1420.09", "104.86"),
        ("3S", date(2025, 3, 1), "1431.41", "109.86"),
        ("5", date(2023, 7, 1), "1234.97", "83.17"),
        ("5", date(2025, 3, 1), "1264.97", "88.17"),
        ("1", date(2022, 11, 1), "1534.64", "126.55"),
        ("6", date(2022, 11, 1), "1160.74", "76.97"),
        ("6", date(2025, 3, 1), "1218.54", "81.97"),
    ],
)
def test_tabellare_and_special_allowance(
    level: str, day: date, base: str, special: str
) -> None:
    """The printed tranches and the indennità speciale of every level."""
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
    on_actual_pay = [b for b in supplements.overtime_bands if b.premium_on_actual_pay]
    assert {b.premium_base for b in on_actual_pay} == {None}
    assert {b.code for b in on_actual_pay} == {
        "OT_ELASTICA_COLLOCAZIONE",
        "OT_ELASTICA_COLLOCAZIONE_BREVE",
        "OT_ELASTICA_AUMENTO",
        "OT_ELASTICA_AUMENTO_BREVE",
    }
    others = {b.premium_base for b in supplements.overtime_bands} - {None}
    assert others == {"minimo_tabellare"}
    shares = {b.base for b in supplements.supplement_bands if not b.fixed_per_hour}
    assert shares == {"minimo_tabellare"}
