"""Multiservizi art. 22: the scatti of the impiegati, the quota of the operai.

CCNL of 8 June 2021, PDF pp. 42-43 and 85, March 2026.

- Impiegati: 6.25% of the tabellare of the level at the time and of 279.60,
  every two years, eight at most: level 4 since July 2025 (915.03 + 279.60) x
  6.25% = 74.66; for the cooperatives (962.00 + 279.60) x 6.25% = 77.60.  "Nel
  caso di passaggio di livello il dipendente mantiene l'importo in cifra".
- Operai: a fixed amount by level from the fifth year in the sector, "fatti
  salvi i passaggi di appalto", "unica quota fissa".
- Allegato 8 (p. 122): the apprentice is paid the tabellare, the contingenza
  and the EDR, "il periodo di apprendistato è computato ai fini
  dell'anzianità di servizio ai sensi dell'art. 22"; art. 4 (p. 19): also the
  one served with the firm that had the contract before.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    Apprentice,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.multiservizi_cases import (
    ANIP,
    COOP,
    IMPIEGATO,
    OPERAIO,
    QUADRO,
    month,
)

pytestmark = [
    pytest.mark.census("multiservizi-anip"),
    pytest.mark.census("multiservizi-cooperative-confapi"),
]

_BOTH = pytest.mark.parametrize("ccnl", [ANIP, COOP], ids=["anip", "cooperative"])


def _more(ccnl: str, level: str, category: WorkerCategory, hired: date) -> Decimal:
    """Return what the seniority adds to the month.

    Returns:
        The gross less the one of a worker just hired.
    """
    old = month(ccnl, 3, level, category, hired=hired)
    return old.period_gross - month(ccnl, 3, level, category).period_gross


@_BOTH
@pytest.mark.parametrize(
    ("level", "amount"),
    [
        ("1", "51.02"),
        ("2", "54.39"),
        ("2par115", "55.50"),
        ("3", "58.18"),
        ("4par125", "62.59"),
        ("4", "63.15"),
        ("5", "66.77"),
        ("6", "82.99"),
    ],
)
def test_the_table_of_the_operai(ccnl: str, level: str, amount: str) -> None:
    """One fixed amount by level after four years."""
    assert _more(ccnl, level, OPERAIO, date(2021, 1, 1)) == Decimal(amount)


@_BOTH
@pytest.mark.parametrize(
    ("hired", "amount"),
    [
        (date(2022, 4, 1), "0"),
        (date(2022, 3, 1), "54.39"),
        (date(2005, 1, 1), "54.39"),
    ],
    ids=["fourth-year", "fifth-year", "twenty-years"],
)
def test_the_operai_from_the_fifth_year(ccnl: str, hired: date, amount: str) -> None:
    """Nothing in the first four years, no further amount later."""
    assert _more(ccnl, "2", OPERAIO, hired) == Decimal(amount)


@_BOTH
def test_the_years_with_the_firm_before(ccnl: str) -> None:
    """Hired in January 2026 with the contract, in the sector since 2021."""
    sector = SeniorityFact.since(date(2021, 1, 1), SenioritySource.EMPLOYER_RECORDS)
    result = month(ccnl, seniority=sector)

    more = result.period_gross - month(ccnl).period_gross
    assert more == Decimal("54.39")


@pytest.mark.parametrize(
    ("ccnl", "amounts"),
    [
        (ANIP, "66.18 70.20 74.66 80.03 95.22 107.28 115.77"),
        (COOP, "68.68 72.90 77.60 83.24 99.21 111.89 120.81"),
    ],
    ids=["anip", "cooperative"],
)
def test_the_scatto_of_each_level(ccnl: str, amounts: str) -> None:
    """The two years end on 31 December 2025: the amount of January 2026.

    The quadro of the cooperatives has the printed 120.81 (tables of 6 August
    2025), of (1,653.44 + 279.60) x 6.25% = 120.815.
    """
    levels = ("2", "3", "4", "5", "6", "7", "Q")
    found = [
        _more(ccnl, code, QUADRO if code == "Q" else IMPIEGATO, date(2024, 1, 1))
        for code in levels
    ]

    assert found == [Decimal(a) for a in amounts.split()]


@_BOTH
def test_the_scatti_are_eight(ccnl: str) -> None:
    """Hired in 2008: seven of 68.79 to January 2022, 72.46 of 2024, no ninth."""
    assert _more(ccnl, "4", IMPIEGATO, date(2008, 1, 1)) == Decimal("553.99")


@pytest.mark.parametrize(
    ("ccnl", "category", "amount"),
    [
        (ANIP, OPERAIO, "63.15"),
        (ANIP, IMPIEGATO, "127.98"),
        (COOP, OPERAIO, "63.15"),
        (COOP, IMPIEGATO, "127.98"),
    ],
    ids=[
        "anip-operaio",
        "anip-impiegato",
        "cooperative-operaio",
        "cooperative-impiegato",
    ],
)
def test_the_passage_of_level(ccnl: str, category: WorkerCategory, amount: str) -> None:
    """From level 2 to 4 in January 2025, in service since January 2021.

    The impiegato keeps two scatti of level 2 in figures, 62.43 of January
    2023 and 65.55 of January 2025; the operaio takes the amount of the level
    of today.
    """
    fact = SeniorityFact(
        62,
        date(2026, 3, 1),
        SenioritySource.EMPLOYER_RECORDS,
        promotion=SeniorityPromotion(effective_on=date(2025, 1, 2), from_level="2"),
    )
    result = month(ccnl, 3, "4", category, hired=date(2021, 1, 1), seniority=fact)

    more = result.period_gross - month(ccnl, 3, "4", category).period_gross
    assert more == Decimal(amount)


@pytest.mark.parametrize(
    ("ccnl", "during", "after"),
    [(ANIP, "1369.30", "1517.52"), (COOP, "1412.60", "1567.43")],
    ids=["anip", "cooperative"],
)
def test_the_apprenticeship_counts_for_the_scatti(
    ccnl: str, during: str, after: str
) -> None:
    """Level 4 since January 2024: level 3 without scatti, then the first one."""
    since = date(2024, 1, 1)
    young = Apprentice(26, "destinazione_4")
    apprentice = month(ccnl, 3, "4", IMPIEGATO, hired=since, contract_type=young)

    assert apprentice.period_gross == Decimal(during)
    qualified = month(ccnl, 3, "4", IMPIEGATO, hired=since)
    assert qualified.period_gross == Decimal(after)
