"""Hand oracle for the art. 24 duty allowances of Multiservizi ANIP.

July 2025, level 2: tabellare 779.21, contingenza 513.96.  Collection 5%
of the retribuzione base: 5% x 1293.17 = 64.66.  The hourly duties on the
173 hours of art. 19: 0.05 x 173 = 8.65, 0.036 x 173 = 6.23,
0.12 x 173 = 20.76, 0.03 x 173 = 5.19.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.rules import _level_chain

_CCNL = load_ccnl("multiservizi-anip")
_MONTH = date(2025, 7, 1)


def _allowances(level: str, roles: frozenset[str]) -> dict[str, Decimal]:
    chain = _level_chain(
        _CCNL, _CCNL.level_by_code(level), 0, roles, _MONTH, is_apprentice=False
    )
    return {a.code: amount for a, amount in chain.allowances}


@pytest.mark.parametrize(
    ("role", "code", "expected"),
    [
        ("riscossione", "COLLECTION", "64.66"),
        ("rimozione_scorie", "SLAG_REMOVAL", "8.65"),
        ("reparti_industriali", "INDUSTRIAL_DEPARTMENTS", "6.23"),
        ("zone_radioattive", "RADIOACTIVE_AREAS", "20.76"),
        ("sottosuolo", "UNDERGROUND", "5.19"),
    ],
)
def test_duty_role_pays_its_allowance(role: str, code: str, expected: str) -> None:
    """Each duty pays its amount to the role holder only."""
    assert _allowances("2", frozenset({role}))[code] == Decimal(expected)
    assert code not in _allowances("2", frozenset())


def test_collection_and_cash_handling_add_up() -> None:
    """Level 2 cashier who also collects: 23.38 (3% x 779.21) + 64.66."""
    paid = _allowances("2", frozenset({"maneggio_denaro", "riscossione"}))
    assert (paid["CASH_HANDLING"], paid["COLLECTION"]) == (
        Decimal("23.38"),
        Decimal("64.66"),
    )


def test_every_level_carries_the_duties() -> None:
    """The duties are of the worker, not of a level."""
    codes = {"COLLECTION", "SLAG_REMOVAL", "UNDERGROUND"}
    for level in _CCNL.levels:
        assert codes <= {a.code for a in level.fixed_allowances}
