"""Chimica, the apprentices of the Lubrificanti e GPL (art. 3 A 7, PDF pp. 16-17).

"il contratto è suddiviso in due periodi di uguale durata": in the first "due
livelli inferiori a quello di destinazione", in the second "un livello inferiore",
both at the "minimo contrattuale".  "I lavoratori apprendisti destinati al livello H
saranno inquadrati per il primo periodo nel livello I e per il secondo periodo, da
assumere in questo specifico caso trascorsi due terzi della durata del contratto,
nel livello H"; "non è possibile individuare il livello I quale livello di
destinazione".

The levels, lowest first: I, H, G, F, E, D, C, B, A, Q2, Q1, at the minimi of July
2026: 1,799; 1,964; 2,078; 2,123; 2,289; 2,485; 2,649; 2,912; 3,146; 3,302; 3,652.
The Q2 has its 158.00 of EAR: 3,460.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.inputs import Apprentice, WorkerCategory
from tests.knowledge.italian_payroll_engine.chimica_cases import month

if TYPE_CHECKING:
    from decimal import Decimal

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")


def _pay(level: str, elapsed: int, programme: int) -> Decimal:
    """Return the gross of September 2026 of an apprentice to ``level``.

    Returns:
        The monthly pay.
    """
    office = WorkerCategory.QUADRO if level[0] == "Q" else WorkerCategory.IMPIEGATO
    contract = Apprentice(elapsed, programme_months=programme)
    facts = {"contract_type": contract, "category": office}
    return month(9, level, "lubrificanti", employment=facts).period_gross


@pytest.mark.parametrize(
    ("level", "elapsed", "pay"),
    [
        ("G", 2, 1799),
        ("G", 8, 1964),
        ("F", 2, 1964),
        ("F", 8, 2078),
        ("E", 2, 2078),
        ("E", 8, 2123),
        ("D", 2, 2123),
        ("D", 8, 2289),
        ("C", 2, 2289),
        ("C", 8, 2485),
        ("B", 2, 2485),
        ("B", 8, 2649),
        ("A", 2, 2649),
        ("A", 8, 2912),
        ("Q2", 2, 2912),
        ("Q2", 8, 3146),
        ("Q1", 2, 3146),
        ("Q1", 8, 3460),
    ],
    ids=[
        f"{level}-{half}"
        for level in ("G", "F", "E", "D", "C", "B", "A", "Q2", "Q1")
        for half in ("first", "second")
    ],
)
def test_the_level_of_each_half(level: str, elapsed: int, pay: int) -> None:
    """Twelve months: two levels below for six, then one."""
    assert _pay(level, elapsed, 12) == pay


@pytest.mark.parametrize(
    ("elapsed", "programme", "pay"),
    [
        (23, 36, 1799),
        (24, 36, 1964),
        (19, 30, 1799),
        (20, 30, 1964),
        (12, 20, 1799),
        (13, 20, 1964),
        (15, 25, 1799),
        (16, 25, 1964),
    ],
    ids=[
        "23-of-36",
        "24-of-36",
        "19-of-30",
        "20-of-30",
        "12-of-20",
        "13-of-20",
        "15-of-25",
        "16-of-25",
    ],
)
def test_the_destination_h(elapsed: int, programme: int, pay: int) -> None:
    """The level I for two thirds of the contract, then the H.

    Two thirds of 20 months are 13.33 and of 25 16.67: the month they fall in, the
    14th and the 17th, is paid at the H (declared reading).
    """
    assert _pay("H", elapsed, programme) == pay


def test_no_apprentice_is_destined_to_the_lowest_level() -> None:
    """The level I is no destination."""
    with pytest.raises(OutOfScopeError):
        _pay("I", 2, 12)
