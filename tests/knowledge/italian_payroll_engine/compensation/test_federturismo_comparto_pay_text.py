"""Industria turistica: the pay of the entertainment firms and the lower venues.

CCNL of 14 November 2016 (PDF pages; the tables of pp. 211, 226 and 227 are
images, read by eye) and circular of Federturismo of 16 January 2025.

- Entertainment, art. 246, p. 211: a table of its own for the hours from 20 to
  6 (p. 205), last printed in April 2013: A1 2.296,77, C2 1.593,56, D2
  1.301,81.  The increases of art. 110 (pp. 118-119: C2 1.468,59 to 1.556,59,
  A1 2.090,74 to 2.216,16, D2 1.224,51 to 1.297,82) and those of the renewal of
  21 December 2024 (C2 1.556,59 to 1.706,59 in May 2026, A1 2.429,72, D2
  1.422,88) were given to every comparto but the travel firms:
  C2 1,593.56 + 88.00 + 150.00 = 1,831.56; A1 2,296.77 + 125.42 + 213.56 =
  2,635.75; D2 1,301.81 + 73.31 + 125.06 = 1,500.18.
- Pubblici esercizi of the third and fourth category, art. 270, pp. 226-227:
  "le paghe base [...] verranno ridotte dei seguenti importi arrotondati": A1
  5,68, C2 3,36, D2 2,58.  Beaches, art. 240, p. 202: the same reductions.
  C2 1,706.59 - 3.36 = 1,703.23; A1 2,424.04; D2 1,420.30.
- Quadri, art. 103, pp. 115-116: "una indennità di funzione mensile
  assorbibile fino a concorrenza dai trattamenti economici individuali
  comunque denominati riconosciuti aziendalmente [...] A decorrere dal 1°
  febbraio 2009 [...] A1 75,00 A2 70,00".
- Travel firms, art. 205, p. 177: "cassiere, addetto al cambio valute [...]
  nella misura del cinque per cento della paga base tabellare": C1 in September
  2026, 1,787.11 x 5% = 89.36.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from tests.knowledge.italian_payroll_engine.federturismo_cases import items, run

pytestmark = pytest.mark.census("industria-turistica-federturismo")

_PE, _BEACH = (
    "pubblici_esercizi_terza_quarta_categoria",
    "stabilimenti_balneari_terza_quarta_categoria",
)


def _base(month: int, subsector: str, level: str, year: int = 2026) -> Decimal:
    result = run(month, subsector, year=year, employment={"level_code": level})
    (item,) = (i for i in result.pay_items if i.kind == "base_salary_earning")
    return item.amount


@pytest.mark.parametrize(
    ("subsector", "level", "expected"),
    [
        ("aziende_intrattenimento", "A1", "2635.75"),
        ("aziende_intrattenimento", "C2", "1831.56"),
        ("aziende_intrattenimento", "D2", "1500.18"),
        (_PE, "A1", "2424.04"),
        (_PE, "C2", "1703.23"),
        (_PE, "D2", "1420.30"),
        (_BEACH, "A1", "2424.04"),
        (_BEACH, "C2", "1703.23"),
        ("pubblici_esercizi", "C2", "1706.59"),
        ("stabilimenti_balneari", "C2", "1706.59"),
        ("parchi", "C2", "1706.59"),
    ],
)
def test_the_table_of_each_comparto_in_september_2026(
    subsector: str, level: str, expected: str
) -> None:
    """The two tables apart, and the general one of the other firms."""
    assert _base(9, subsector, level) == Decimal(expected)


@pytest.mark.parametrize(
    ("year", "month", "expected"),
    [
        (2026, 4, "1796.56"),
        (2026, 5, "1831.56"),
        (2027, 3, "1831.56"),
        (2027, 4, "1881.56"),
    ],
)
def test_the_entertainment_table_takes_the_increases_of_the_renewal(
    year: int, month: int, expected: str
) -> None:
    """C2: 124.97 above the general table at every date."""
    assert _base(month, "aziende_intrattenimento", "C2", year) == Decimal(expected)


def test_a_run_without_a_comparto_never_has_the_entertainment_table() -> None:
    """The night table is paid only to the firm that states it."""
    result = run(9, None, employment={"level_code": "C2"})
    (item,) = (i for i in result.pay_items if i.kind == "base_salary_earning")
    assert item.amount == Decimal("1706.59")
    (notice,) = (i for i in result.issues if i.code == "pay_table_subsector_default")
    assert "aziende_intrattenimento" in notice.message


@pytest.mark.parametrize(
    ("level", "individual", "expected"),
    [
        ("A1", (), "75.00"),
        ("A2", (), "70.00"),
        ("A1", ("30",), "45.00"),
        ("A1", ("30", "45"), None),
        ("A2", ("200",), None),
    ],
)
def test_the_individual_pay_absorbs_the_function_allowance(
    level: str, individual: tuple[str, ...], expected: str | None
) -> None:
    """75 or 70 euro less what the worker already has, down to nothing."""
    elements = tuple(
        IndividualElement(code=f"element_{amount}", monthly=Decimal(amount))
        for amount in individual
    )
    result = run(9, employment={"level_code": level, "individual_elements": elements})
    paid = [a for a in items(result, "FUNZIONE").values() if a]
    assert paid == ([] if expected is None else [Decimal(expected)])


@pytest.mark.parametrize(
    ("subsector", "roles", "expected"),
    [
        ("imprese_viaggi_turismo", {"cassiere_agenzia_viaggi"}, ["89.36"]),
        ("imprese_viaggi_turismo", set(), []),
    ],
)
def test_the_cashier_of_a_travel_firm_has_five_per_cent(
    subsector: str, roles: set[str], expected: list[str]
) -> None:
    """The table of the travel firms, whatever the scatti."""
    result = run(
        9,
        subsector,
        hired=date(2019, 1, 1),
        employment={"level_code": "C1", "roles": frozenset(roles)},
    )
    paid = [str(a) for a in items(result, "CASSA").values()]
    assert paid == expected
