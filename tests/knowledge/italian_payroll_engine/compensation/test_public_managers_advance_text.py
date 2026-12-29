"""The advance of the 2025-2027 renewal of the public managers.

L. 207/2024 art. 1 c. 128: 0.6% of the tabellare from 1 April 2025 and 1% from 1
July 2025, which the contracts of 2022-2024 keep until the renewal is signed.  RGS
prints the amounts (MINISTERI, FUNZIONI-LOCALI and SANITA-IVC-2025.pdf); its table
for the schools is older than their contract, so the 1% is on the new tabellare.

- 50,005.77 / 13 = 3,846.60 (50,005.73 / 13 = 3,846.59 the schools): 38.47;
- prima fascia 63,807.87 / 13 = 4,908.30: 49.08;
- segretario of fascia C 40,004.59 / 13 = 3,077.28: 30.77.

The comparti have signed the renewal, whose increases are "comprensivi
dell'anticipazione" (Funzioni centrali and locali, Istruzione e ricerca).
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.employment.category.models import WorkerCategory
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run

ADVANCE = "allowance_ANTICIPAZIONE_2025_2027"


@pytest.mark.parametrize("thirteenth", [False, True], ids=["month", "thirteenth"])
@pytest.mark.parametrize(
    ("area", "level", "expected"),
    [
        ("funzioni-centrali", "DIRIGENTE_SANITARIO", "38.47"),
        ("funzioni-centrali", "SECONDA_FASCIA", "38.47"),
        ("funzioni-centrali", "PRIMA_FASCIA", "49.08"),
        ("funzioni-locali", "SEGRETARIO_C", "30.77"),
        ("funzioni-locali", "DIRIGENTE", "38.47"),
        ("istruzione-ricerca", "SECONDA_FASCIA", "38.47"),
        ("istruzione-ricerca", "PRIMA_FASCIA", "49.08"),
        ("sanitaria-area-sanita", "DIRIGENTE", "38.47"),
        ("sanitaria-medico-veterinaria", "DIRIGENTE", "38.47"),
    ],
)
def test_the_advance_is_one_percent(
    area: str, level: str, expected: str, *, thirteenth: bool
) -> None:
    """Thirteen payments of 1% of the tabellare."""
    result = run(
        12,
        ccnl=f"dirigenza-{area}-aran",
        level=level,
        category=WorkerCategory.DIRIGENTE,
        roles=frozenset(),
        thirteenth=thirteenth,
    )

    paid = [i.amount for i in result.pay_items if i.item_id.startswith(ADVANCE)]
    assert paid == [Decimal(expected)]


@pytest.mark.parametrize(
    ("ccnl", "level", "tabellare"),
    [
        ("funzioni-locali-aran", "OPERATORI", "1724.21"),
        ("funzioni-centrali-aran", "OPERATORI", "1743.47"),
        ("istruzione-ricerca-aran", "ASSISTENTE", "1688.33"),
    ],
)
def test_the_signed_renewals_hold_it(ccnl: str, level: str, tabellare: str) -> None:
    """The tabellare of 2026 is the renewed one and no advance is beside it."""
    result = run(
        3,
        ccnl=ccnl,
        level=level,
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset(),
    )

    base = [i.amount for i in result.pay_items if i.item_id.startswith("base_salary")]
    assert base == [Decimal(tabellare)]
    assert not [i for i in result.pay_items if i.item_id.startswith(ADVANCE)]
