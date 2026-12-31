"""Edilizia artigianato: the pay of the professional apprentices, March 2026.

Allegato D of the text of 20 May 2025 (FENEAL print, sha256
0c6e4b8d8ade933714625ae443c2fce283ad503acf121c22bd5177dfe7bc5d94), PDF pages.

- Art. 6 (pp. 167-168): 60 months for the 1st group, 51 for the 2nd, 48 for the
  3rd, 36 for the 4th.  The impiegati who end at levels 2 and 3 have the duration
  of the 3rd group; at 4 and 5 "la stessa durata e progressione retributiva del
  2° gruppo"; at 6 and 7 those of the 1st.
- Art. 7 (pp. 168-169): the percentages are on the minimo, the contingenza, the
  indennità territoriale, the EVR and the riposi annui of level 2, of level 3 for
  the groups 1 and 2: 1,280.15 + 515.27 and 1,426.72 + 517.85.  The EDR is not in
  the list: whole.
- Art. 8 (p. 169): the 1st group ends at levels 4 and 5, the 2nd at 3, the 3rd and
  the 4th at 2.
- Art. 9 (pp. 169-170): the specialist groups, 54, 45 and 42 months.

74% of level 3 is 1,055.77 + 383.21 = 1,438.98, and 10.33 of EDR: 1,449.31.  74% of
level 2 is 947.31 + 381.30 = 1,328.61: 1,338.94.  After the 60 months an impiegato of
level 7 has 2,218.96 + 534.28 + 10.33 = 2,763.57.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.selection.rules import select_track
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_CNA = "edilizia-artigianato-cna"


def _pay(worker: str, months: int, track: str | None = None) -> dict[str, Decimal]:
    hours = 173 if "operaio" in worker else None
    result = building_payslip(
        f"{_CNA} {worker}", hours=hours, apprentice=Apprentice(months, track=track)
    )
    return {i.item_id.split("_2026")[0]: i.amount for i in result.pay_items}


def _fixed(worker: str, months: int, track: str | None = None) -> Decimal:
    items = _pay(worker, months, track)
    return sum(
        (items[k] for k in ("base_salary", "allowance_CONTINGENZA", "allowance_EDR")),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("worker", "months", "monthly"),
    [
        ("5 operaio", 0, "1449.31"),
        ("4 operaio", 0, "1449.31"),
        ("3 operaio", 0, "1449.31"),
        ("2 operaio", 0, "1338.94"),
        ("7 impiegato", 0, "1449.31"),
        ("6 impiegato", 0, "1449.31"),
        ("5 impiegato", 0, "1449.31"),
        ("4 impiegato", 0, "1449.31"),
        ("3 impiegato", 0, "1338.94"),
        ("2 impiegato", 0, "1338.94"),
        ("5 operaio", 59, "1877.12"),
        ("3 operaio", 50, "1877.12"),
        ("2 operaio", 35, "1733.93"),
        ("3 impiegato", 47, "1733.93"),
        ("4 impiegato", 50, "1877.12"),
        ("7 impiegato", 59, "1877.12"),
    ],
)
def test_the_first_and_the_last_semester(
    worker: str, months: int, monthly: str
) -> None:
    """Arts. 6 to 8: 74% and 96% of the level of the group, and the EDR whole."""
    assert _fixed(worker, months) == Decimal(monthly)


@pytest.mark.parametrize(
    ("worker", "months", "monthly"),
    [
        ("7 impiegato", 60, "2763.57"),
        ("4 impiegato", 51, "2064.33"),
        ("3 impiegato", 48, "1954.90"),
        ("5 operaio", 60, "2179.28"),
        ("2 operaio", 36, "1805.75"),
    ],
)
def test_after_the_training_the_pay_is_that_of_the_level(
    worker: str, months: int, monthly: str
) -> None:
    """Art. 8: the level reached, not the one the percentages were on."""
    assert _fixed(worker, months) == Decimal(monthly)


@pytest.mark.parametrize(
    ("months", "monthly"),
    [
        (6, "1488.21"),
        (12, "1546.54"),
        (18, "1546.54"),
        (24, "1682.66"),
        (36, "1779.89"),
        (48, "1877.12"),
    ],
)
def test_the_semesters_of_the_first_group(months: int, monthly: str) -> None:
    """Art. 7: 76, 79, 79, 86, 91 and 96%, each element to the cent."""
    assert _fixed("5 operaio", months) == Decimal(monthly)


def test_the_third_group_of_the_operai_is_named() -> None:
    """Month 18: 79% of 1,795.42 in the 3rd group, 86% in the 4th, and 10.33."""
    assert _fixed("2 operaio", 18, "gruppo_3_operai") == Decimal("1428.71")
    assert _fixed("2 operaio", 18) == Decimal("1554.39")


@pytest.mark.parametrize(
    ("worker", "track", "months", "monthly"),
    [
        ("5 operaio", "specialistico_1sp", 0, "1527.09"),
        ("5 operaio", "specialistico_1sp", 53, "1877.12"),
        ("4 operaio", "specialistico_2sp", 12, "1565.99"),
        ("4 operaio", "specialistico_2sp", 44, "1877.12"),
        ("3 operaio", "specialistico_3sp", 0, "1527.09"),
        ("3 operaio", "specialistico_3sp", 41, "1779.89"),
    ],
)
def test_the_specialist_groups(
    worker: str, track: str, months: int, monthly: str
) -> None:
    """Art. 9: 78% of 1,944.57 in the first year, up to 96%; 91% the 3 Sp."""
    assert _fixed(worker, months, track) == Decimal(monthly)


def test_the_percentages_of_an_operaio_are_on_the_reduced_pay() -> None:
    """Art. 7: 4.95% of 1,438.98; Art. 21 of the CCNL: 18.5% of it."""
    items = _pay("5 operaio", 0)

    assert items["riposi_annui"] == Decimal("71.23")
    assert items["cassa_edile"] == Decimal("266.21")


def test_the_category_tells_the_group_of_level_3() -> None:
    """An operaio of level 3 is of the 2nd group, an impiegato of the 3rd."""
    ccnl = load_ccnl(_CNA)
    with pytest.raises(MissingRequiredFactError, match="category"):
        select_track(ccnl, ccnl.level_by_code("3"), Apprentice(0))
