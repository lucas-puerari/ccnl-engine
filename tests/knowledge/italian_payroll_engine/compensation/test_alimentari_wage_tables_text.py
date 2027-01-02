"""Alimentari (Federalimentare), arts. 51-53, PDF pp. 116-122.

Art. 51 lettera A, p. 116: "I minimi tabellari (paga base) sono quelli che
risultano dalla tabella che segue", with the new minima from 1/01/2026 and
1/01/2027; the viaggiatori o piazzisti of categories I and II take those of
levels 2 and 3.  Lettera D, p. 118: the I.A.R. from 1/12/2023 and from
1/09/2027.  Art. 52, p. 121: contingenza "IMPORTI CONGELATI AL 1°/11/1991"
and an E.D.R. "di euro 10,33 mensili per 13 mensilità".  Art. 53, p. 122:
"cinque aumenti biennali periodici", the single step by level.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

_C = load_ccnl("alimentari-federalimentare")
_LEVELS = ("1S", "1", "2", "3A", "3", "4", "5", "6")


def _table(values: str) -> dict[str, Decimal]:
    return dict(zip(_LEVELS, (Decimal(v) for v in values.split()), strict=True))


def _allowance(code: str, on: date) -> dict[str, Decimal]:
    return {
        level.code: next(
            a for a in level.fixed_allowances if a.code == code
        ).monthly.value_at(on)
        for level in _C.levels
        if not level.subsectors
    }


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("on", "minima"),
    [
        (
            date(2026, 1, 1),
            "2770.85 2409.40 1987.80 1746.84 1566.16 1445.65 1325.21 1204.74",
        ),
        (
            date(2027, 1, 1),
            "2836.32 2466.34 2034.77 1788.12 1603.17 1479.82 1356.52 1233.20",
        ),
    ],
    ids=["2026", "2027"],
)
def test_the_minimum_table(on: date, minima: str) -> None:
    """Art. 51 lettera A: the new minima from January 2026 and January 2027."""
    assert {
        level.code: level.base_salary.value_at(on)
        for level in _C.levels
        if not level.subsectors
    } == _table(minima)


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize(
    ("on", "iar"),
    [
        (date(2026, 3, 1), "151.11 131.39 108.40 95.26 85.41 78.84 72.27 65.70"),
        (date(2027, 9, 1), "169.57 147.45 121.65 106.90 95.85 88.47 81.10 73.73"),
    ],
    ids=["from-december-2023", "from-september-2027"],
)
def test_the_iar_table(on: date, iar: str) -> None:
    """Art. 51 lettera D: the two tranches of the I.A.R."""
    assert _allowance("IAR", on) == _table(iar)


@pytest.mark.census("alimentari-federalimentare")
def test_the_contingency_and_edr() -> None:
    """Art. 52: frozen contingenza by level and 10.33 EUR of E.D.R. for all."""
    on = date(2026, 3, 1)
    assert _allowance("CONTINGENZA", on) == _table(
        "545.72 538.70 530.51 525.83 522.32 519.99 517.65 515.31"
    )
    assert set(_allowance("EDR", on).values()) == {Decimal("10.33")}


@pytest.mark.census("alimentari-federalimentare")
def test_five_biennial_steps() -> None:
    """Art. 53: five steps, one every two years, the single step by level."""
    steps = _C.parameters.seniority_increments
    assert steps is not None
    assert (steps.cadence_months, steps.maximum_count) == (24, 5)
    assert {
        code: amount.value_at(date(2026, 3, 1))
        for code, amount in steps.amount_by_level.items()
    } == _table("51.42 44.71 36.89 32.42 29.06 26.83 24.59 22.35")
