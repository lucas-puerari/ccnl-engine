"""Area Meccanica artigianato: pay of the Orafi, Restauro and Odontotecnica.

Renewal of 19 November 2024, signed scan pp. 28-29 (the print of EBNA, p. 150,
has the first column of the Orafi wrong).  Increments of five biennia: Orafi
art. 70 (EBNA p. 207), Restauro art. 70 (p. 208), Odontotecnica art. 94 (p. 237).
A worker hired on 1 January 2020 has three of them in March 2026.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.metal_builders import (
    crafts_run,
    posted,
)

pytestmark = pytest.mark.census("metalmeccanico-artigianato")

_FIXED = {"1Q": WorkerCategory.QUADRO, "1QS": WorkerCategory.QUADRO}
_ORAFI = {
    "1Q": ("2081.99", "33.57"),
    "1": ("2081.99", "33.57"),
    "2": ("1939.74", "29.79"),
    "3": ("1765.67", "24.95"),
    "4": ("1660.64", "22.31"),
    "5": ("1596.86", "20.68"),
}
_RESTAURO = {
    "1QS": ("2754.48", "32.94"),
    "1Q": ("2754.48", "32.94"),
    "1": ("2586.42", "29.08"),
    "2": ("1989.37", "26.13"),
    "3": ("1848.69", "24.29"),
    "4": ("1823.55", "21.72"),
    "5": ("1709.27", "20.24"),
}
_ODONTO = {
    "1S": ("2172.40", "35.43"),
    "1": ("1964.73", "29.95"),
    "2": ("1861.07", "27.04"),
    "3": ("1682.32", "22.27"),
    "4": ("1584.00", "19.84"),
    "5": ("1517.02", "18.14"),
}
_ROWS = [
    (sector, level, *amounts)
    for sector, table in (
        ("orafi", _ORAFI),
        ("restauro", _RESTAURO),
        ("odontotecnica", _ODONTO),
    )
    for level, amounts in table.items()
]


@pytest.mark.parametrize(
    ("sector", "level", "minimum", "step"),
    _ROWS,
    ids=[f"{row[0]}-{row[1]}" for row in _ROWS],
)
def test_the_table_of_the_sector(
    sector: str, level: str, minimum: str, step: str
) -> None:
    """The minimum of 1 March 2026 and three increments of the sector."""
    category = _FIXED.get(level, WorkerCategory.IMPIEGATO)
    paid = posted(crafts_run(sector=sector, level=level, category=category))
    assert paid["base_salary"] == Decimal(minimum)
    assert paid["seniority"] == 3 * Decimal(step)


@pytest.mark.parametrize(
    ("sector", "sixth", "step", "fourth"),
    [
        ("orafi", "1532.25", "18.51", "1680.64"),
        ("restauro", "1671.42", "18.40", "1867.55"),
        ("odontotecnica", "1467.89", "16.70", "1593.00"),
    ],
    ids=["orafi", "restauro", "odontotecnica"],
)
def test_the_last_increase_of_november(
    sector: str, sixth: str, step: str, fourth: str
) -> None:
    """From 1 November 2026, at the sixth level (a year of service) and the fourth."""
    assert posted(crafts_run(sector=sector, month=11))["base_salary"] == Decimal(fourth)
    new = crafts_run(
        sector=sector,
        level="6",
        month=11,
        employment_period=EmploymentPeriod(date(2026, 3, 2), None),
        seniority=SeniorityFact.since(
            date(2024, 10, 1), SenioritySource.EMPLOYER_RECORDS
        ),
    )
    assert posted(new)["base_salary"] == Decimal(sixth)
    assert posted(new)["seniority"] == Decimal(step)


@pytest.mark.parametrize(
    ("sector", "level", "roles", "code", "amount"),
    [
        ("restauro", "1QS", (), "IND_QUADRO_SUPER", "50.00"),
        ("restauro", "1Q", (), "IND_QUADRI", "70.00"),
        ("orafi", "1Q", (), "IND_QUADRI", "70.00"),
        (
            "restauro",
            "4",
            ("tecnico_restauro_senior",),
            "IND_RUOLO_STRATEGICO",
            "100.00",
        ),
        (
            "odontotecnica",
            "1S",
            ("funzioni_direttive",),
            "IND_FUNZIONI_DIRETTIVE",
            "50.00",
        ),
        ("odontotecnica", "4", ("maneggio_denaro",), "MANEGGIO_DENARO", "95.04"),
    ],
    ids=[
        "quadro-super",
        "quadro-restauro",
        "quadro-orafi",
        "tecnico-senior",
        "direttivi-1S",
        "metalli-preziosi",
    ],
)
def test_the_allowances_of_the_sector(
    sector: str, level: str, roles: tuple[str, ...], code: str, amount: str
) -> None:
    """Arts. 22, 29 and 90: one allowance each, 6% of 1584.00 for the metals."""
    category = _FIXED.get(level, WorkerCategory.IMPIEGATO)
    paid = posted(
        crafts_run(
            sector=sector, level=level, category=category, roles=frozenset(roles)
        )
    )
    held = {name: paid[name] for name in paid if name.startswith("allowance_")}
    assert held == {f"allowance_{code}": Decimal(amount)}


@pytest.mark.parametrize(
    ("sector", "level"),
    [
        ("orafi", "2bis"),
        ("restauro", "2bis"),
        ("odontotecnica", "2bis"),
        ("odontotecnica", "1Q"),
        ("orafi", "1S"),
        ("odontotecnica", "1QS"),
        (None, "1S"),
    ],
)
def test_a_level_of_another_sector_is_refused(sector: str | None, level: str) -> None:
    """The tables of art. 29 do not print the level for the sector."""
    with pytest.raises(InvalidInputError):
        crafts_run(sector=sector, level=level, category=None)


def test_the_first_level_of_the_dental_technicians_has_operai() -> None:
    """Art. 91 (p. 232) gives the notice of the operai of categories 1S, 1 and 2."""
    paid = posted(crafts_run(sector="odontotecnica", level="1"))
    assert paid["base_salary"] == Decimal("1964.73")
    with pytest.raises(InvalidInputError):
        crafts_run(sector="orafi", level="1")


@pytest.mark.parametrize(
    ("sector", "category", "hired", "minimum"),
    [
        ("orafi", WorkerCategory.OPERAIO, date(2024, 4, 1), "1514.02"),
        ("orafi", WorkerCategory.OPERAIO, date(2024, 3, 1), "1596.86"),
        ("orafi", WorkerCategory.IMPIEGATO, date(2025, 3, 1), "1596.86"),
        ("odontotecnica", WorkerCategory.OPERAIO, date(2025, 6, 1), "1459.60"),
        ("odontotecnica", WorkerCategory.OPERAIO, date(2025, 5, 1), "1517.02"),
        ("odontotecnica", WorkerCategory.IMPIEGATO, date(2023, 1, 1), "1459.60"),
        ("restauro", WorkerCategory.IMPIEGATO, date(2024, 4, 1), "1632.04"),
        ("restauro", WorkerCategory.IMPIEGATO, date(2024, 3, 1), "1709.27"),
    ],
    ids=[
        "orafi-operaio-23",
        "orafi-operaio-24",
        "orafi-impiegato-12",
        "odonto-operaio-9",
        "odonto-operaio-10",
        "odonto-impiegato-never",
        "restauro-impiegato-23",
        "restauro-impiegato-24",
    ],
)
def test_from_the_sixth_level_to_the_fifth(
    sector: str, category: WorkerCategory, hired: date, minimum: str
) -> None:
    """24 and 12 months (p. 75), 10 for the operai (p. 91), 24 for all (p. 103)."""
    result = crafts_run(
        sector=sector,
        level="6",
        category=category,
        employment_period=EmploymentPeriod(hired, None),
    )
    assert posted(result)["base_salary"] == Decimal(minimum)


@pytest.mark.parametrize(
    ("sector", "category", "hired", "told"),
    [
        ("odontotecnica", WorkerCategory.IMPIEGATO, date(2025, 9, 30), True),
        ("odontotecnica", WorkerCategory.IMPIEGATO, date(2025, 10, 1), False),
        ("odontotecnica", WorkerCategory.OPERAIO, date(2025, 9, 1), False),
        ("metalmeccanica", WorkerCategory.IMPIEGATO, date(2025, 9, 1), False),
    ],
    ids=["six-months", "ends-on-1-april", "operaio", "another-sector"],
)
def test_the_dental_clerk_with_a_certificate(
    sector: str, category: WorkerCategory, hired: date, *, told: bool
) -> None:
    """P. 95: to category 4 after 6 months, 1,584.00 against 1,517.02 in March.

    The certificate is not a fact of the run: it says so and keeps level 5.
    """
    result = crafts_run(
        sector=sector,
        level="5",
        category=category,
        employment_period=EmploymentPeriod(hired, None),
    )
    found = [i.message for i in result.issues if i.code == "level_passage_reached"]

    assert bool(found) is told
    assert all("4 is 66.98 a month higher" in message for message in found)


@pytest.mark.parametrize(
    ("hired", "asked"),
    [(date(2025, 6, 1), False), (date(2025, 5, 1), True), (date(2020, 1, 1), True)],
    ids=["nine-months", "ten-months", "years-later"],
)
def test_a_dental_worker_of_unknown_category(hired: date, *, asked: bool) -> None:
    """From the tenth month on, only an operaio passes: the category is asked."""
    result = crafts_run(
        sector="odontotecnica",
        level="6",
        category=None,
        employment_period=EmploymentPeriod(hired, None),
    )
    assert posted(result)["base_salary"] == Decimal("1459.60")
    codes = {issue.code for issue in result.issues}
    assert ("entry_level_category_unknown" in codes) is asked
    assert "entry_level_start_unknown" not in codes


def test_a_dental_worker_with_no_dates_at_all() -> None:
    """With neither the hire nor the start in the level the start is asked."""
    result = crafts_run(
        sector="odontotecnica", level="6", category=None, employment_period=None
    )
    codes = {issue.code for issue in result.issues}
    assert "entry_level_start_unknown" in codes


@pytest.mark.parametrize(
    ("sector", "level", "five"),
    [
        ("orafi", "4", "111.55"),
        ("orafi", "1", "167.85"),
        ("odontotecnica", "4", "99.20"),
        ("odontotecnica", "1S", "177.15"),
        ("restauro", "4", "108.60"),
        ("restauro", "1QS", "164.70"),
    ],
)
def test_the_five_increments_of_the_sector(sector: str, level: str, five: str) -> None:
    """Hired in January 2016: 5 x 22.31, 33.57, 19.84, 35.43, 21.72 and 32.94."""
    category = WorkerCategory.QUADRO if level == "1QS" else WorkerCategory.IMPIEGATO
    result = crafts_run(
        sector=sector,
        level=level,
        category=category,
        employment_period=EmploymentPeriod(date(2016, 1, 1)),
    )

    assert posted(result)["seniority"] == Decimal(five)
