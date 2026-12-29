"""Area comunicazione arts. 58 and 67: five increments, one every two years.

Signed text of 27 February 2018, PDF pages.

- Arts. 58 (p. 50) and 67 (p. 55): the amounts of the levels, from 10.33 of the 6th
  to 16.01 of 1 A.
- Art. 58: who follows a path of art. 24 matures them "dal 1° giorno del mese
  successivo a quello in cui il lavoratore avrà completato il proprio iter".
- Art. 67, of the impiegati alone: "decorre dal compimento del 20° anno di età".
- Art. 24 (pp. 24-25): 12 months at level 6, then the 5th; 24 at the 5th, 12 for who
  comes from the apprenticeship, then 5 bis.
- Art. 36 n. 19 of the renewal of 2024 (PDF p. 12): 10.00 euro every two years to
  the apprentices, from 1 January 2025, who then have the amounts of the level.
- Art. 36 n. 16 of 2018 (p. 37): the apprenticeship is service "ad esclusione degli
  aumenti periodici di anzianità".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    Apprentice,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.comunicazione_cases import artisan, issues
from tests.knowledge.italian_payroll_engine.employment.builders import amounts

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_O, _I, _Q = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO
_TWO = "artigiane_gruppo_2"
_HIRED = date(2020, 1, 1)


@pytest.mark.parametrize("category", [_O, _I], ids=["operaio", "impiegato"])
@pytest.mark.parametrize(
    ("level", "five"),
    [
        ("6", "51.65"),
        ("5", "56.80"),
        ("5bis", "59.40"),
        ("4", "63.25"),
        ("3", "67.15"),
        ("2", "71.00"),
    ],
)
def test_the_five_increments(level: str, five: str, category: WorkerCategory) -> None:
    """Ten years after the hire, and no more after twelve."""
    for hired in (date(2016, 3, 1), date(2014, 3, 1)):
        result = artisan(level=level, hired=hired, category=category)
        assert amounts(result, "seniority") == [Decimal(five)]


@pytest.mark.parametrize(
    ("level", "category"), [("1B", _I), ("1A", _Q)], ids=["1B", "1A-quadro"]
)
def test_the_five_increments_of_the_first_levels(
    level: str, category: WorkerCategory
) -> None:
    """Five times 16.01."""
    result = artisan(level=level, hired=date(2016, 3, 1), category=category)

    assert amounts(result, "seniority") == [Decimal("80.05")]


@pytest.mark.parametrize(
    ("hired", "increments"),
    [
        (date(2024, 4, 1), "0"),
        (date(2024, 3, 2), "0"),
        (date(2024, 3, 1), "12.65"),
        (date(2022, 3, 1), "25.30"),
    ],
    ids=["23-months", "two-years-on-1-march", "two-years", "four-years"],
)
def test_the_month_of_an_increment(hired: date, increments: str) -> None:
    """Paid from the month after the one the two years end in."""
    paid = amounts(artisan(hired=hired), "seniority")

    assert sum(paid) == Decimal(increments)


@pytest.mark.parametrize(
    ("role", "increments"),
    [
        (None, "37.95"),
        ("iter_dal_livello_6", "12.65"),
        ("iter_dal_livello_5", "25.30"),
        ("iter_dal_livello_5_ex_apprendista", "25.30"),
    ],
)
def test_the_path_of_the_first_levels(role: str | None, increments: str) -> None:
    """Six years and two months from the hire, less 36, 24 or 12 months."""
    roles = frozenset() if role is None else frozenset({role})
    result = artisan(hired=_HIRED, roles=roles)

    assert amounts(result, "seniority") == [Decimal(increments)]


@pytest.mark.parametrize(
    ("category", "level", "born", "increments"),
    [
        (_O, "4", date(2002, 6, 15), "37.95"),
        (_I, "4", None, "37.95"),
        (_I, "4", date(1990, 6, 15), "37.95"),
        (_I, "4", date(2002, 6, 15), "12.65"),
        (_Q, "1A", date(2002, 6, 15), "16.01"),
    ],
    ids=["operaio", "not-stated", "older", "impiegato", "quadro"],
)
def test_the_service_before_the_age_of_twenty(
    category: WorkerCategory, level: str, born: date | None, increments: str
) -> None:
    """Hired in January 2020, twenty in June 2022: not counted for the impiegati."""
    service = SeniorityFact(
        74, date(2026, 3, 1), SenioritySource.EMPLOYER_RECORDS, birth_date=born
    )
    result = artisan(level=level, hired=_HIRED, category=category, seniority=service)

    assert amounts(result, "seniority") == [Decimal(increments)]


@pytest.mark.parametrize(
    ("level", "hired", "told"),
    [
        ("6", date(2025, 4, 1), False),
        ("6", date(2025, 3, 1), True),
        ("5", date(2024, 4, 1), False),
        ("5", date(2024, 3, 1), True),
        ("4", date(2020, 1, 1), False),
    ],
)
def test_the_months_a_worker_stays_at_a_level(
    level: str, hired: date, *, told: bool
) -> None:
    """Twelve at the 6th and twenty-four at the 5th, then the run says so."""
    result = artisan(level=level, hired=hired)

    assert ("level_passage_reached" in issues(result)) is told


@pytest.mark.parametrize(
    ("hired", "elapsed", "month", "increments"),
    [
        (date(2024, 1, 1), 26, 3, "0"),
        (date(2024, 1, 1), 35, 12, "0"),
        (date(2025, 3, 1), 12, 3, "0"),
    ],
    ids=["26-months", "35-months", "hired-in-2025"],
)
def test_the_increments_of_an_apprentice_start_in_2025(
    hired: date, elapsed: int, month: int, increments: str
) -> None:
    """No service before 1 January 2025 counts: the first is due in January 2027."""
    result = artisan(
        hired=hired,
        month=month,
        contract_type=Apprentice(months_elapsed=elapsed, track=_TWO),
    )

    assert sum(amounts(result, "seniority")) == Decimal(increments)


@pytest.mark.parametrize(("months", "paid"), [(24, "10"), (48, "20")])
def test_the_amount_of_the_apprentice(months: int, paid: str) -> None:
    """Ten euro for each two years of the service the employer states."""
    service = SeniorityFact(months, date(2026, 3, 1), SenioritySource.EMPLOYER_RECORDS)
    result = artisan(
        hired=date(2024, 3, 1),
        seniority=service,
        contract_type=Apprentice(months_elapsed=24, track=_TWO),
    )

    assert amounts(result, "seniority") == [Decimal(paid)]


@pytest.mark.parametrize(
    ("hired", "elapsed", "month", "increments"),
    [
        (date(2018, 1, 1), 98, 3, "12.65"),
        (date(2019, 12, 1), 75, 3, "0"),
        (date(2020, 1, 1), 74, 3, "0"),
        (date(2020, 1, 2), 83, 12, "0"),
    ],
    ids=["ended-in-2022", "ended-in-2024", "ended-on-the-eve", "open-in-2025"],
)
def test_the_worker_kept_on_counts_from_the_qualification(
    hired: date, elapsed: int, month: int, increments: str
) -> None:
    """Five years of training that mature nothing before 2025.

    Who was qualified in December 2022 has an increment from January 2025.
    Counted from the hire they would be four, 50.60, and three for the others, 37.95.
    """
    trained = Apprentice(
        months_elapsed=elapsed, track=_TWO, hired_on_unemployment_benefit=False
    )
    result = artisan(hired=hired, month=month, contract_type=trained)

    assert sum(amounts(result, "seniority")) == Decimal(increments)
