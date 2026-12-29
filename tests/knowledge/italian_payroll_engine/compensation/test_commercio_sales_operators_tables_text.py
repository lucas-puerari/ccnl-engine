"""Commercio, operatori di vendita: the fixed monthly pay, protocol arts. 15 and 29.

2026 text, "Minimi contrattuali" of the operatori di vendita (PDF pp. 486-488),
paga base and contingenza: Tab. G from April 2024 "I categoria 1125,64 530,04
1655,68, II categoria 943,44 526,11 1469,55"; Tab. H from March 2025 1153,96
and 967,22; Tab. I from November 2025 1187,00 and 994,96; Tab. L from November
2026 1220,04 and 1022,70; Tab. M from February 2027 1257,80 and 1054,40.  Art.
15: for the operatore paid also by commission "per retribuzione si intende la
media mensile dei guadagni globali percepiti nei dodici mesi precedenti": the
two levels are commission levels.

Accordo integrativo of 28 March 2024, PDF p. 64, "Paga base dal 1/4/2023",
"Operatori di vendita": I categoria 1059,56, II categoria 887,96.  The first
tranche of the renewal is 1125.64 - 1059.56 = 66.08 and 943.44 - 887.96 = 55.48.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

_CCNL = load_ccnl("commercio-confcommercio")


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("day", "first", "second"),
    [
        (date(2024, 4, 1), "1125.64", "943.44"),
        (date(2025, 3, 1), "1153.96", "967.22"),
        (date(2025, 11, 1), "1187.00", "994.96"),
        (date(2026, 11, 1), "1220.04", "1022.70"),
        (date(2027, 2, 1), "1257.80", "1054.40"),
    ],
    ids=["tab_g", "tab_h", "tab_i", "tab_l", "tab_m"],
)
def test_the_paga_base_of_each_table(day: date, first: str, second: str) -> None:
    """The paga base of I and II categoria from each table's month."""
    for code, amount in (("OV1", first), ("OV2", second)):
        assert _CCNL.level_by_code(code).base_salary.value_at(day) == Decimal(amount)


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(("code", "amount"), [("OV1", "530.04"), ("OV2", "526.11")])
def test_the_contingenza_of_each_category(code: str, amount: str) -> None:
    """Paga base plus contingenza is the total column of the tables."""
    allowances = {a.code: a for a in _CCNL.level_by_code(code).fixed_allowances}
    contingenza = allowances["CONTINGENZA_EDR"].monthly
    assert contingenza.value_at(date(2026, 12, 1)) == Decimal(amount)


@pytest.mark.census("commercio-confcommercio")
def test_the_two_categories_are_commission_levels() -> None:
    """Art. 15: their extra months read the commission average."""
    work = _CCNL.work_rules
    assert work is not None
    assert work.commission_pay is not None
    assert set(work.commission_pay.average_levels) == {"OV1", "OV2"}


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("code", "tranche"), [("OV1", "66.08"), ("OV2", "55.48")], ids=["first", "second"]
)
def test_the_paga_base_before_the_renewal(code: str, tranche: str) -> None:
    """The April 2024 table less the first tranche is the one of April 2023."""
    (renewal,) = _CCNL.parameters.renewals
    april = _CCNL.level_by_code(code).base_salary.value_at(date(2024, 4, 1))
    assert april - renewal.minimum_before[code] == Decimal(tranche)
