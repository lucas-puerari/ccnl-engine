"""Chimica-farmaceutica: exit in the probation, EAR absorbed, money handling.

Text of 19 July 2018 (PDF 614506cd0a95), September 2026 unless stated:

- art. 2 (pp. 11-12): "Ai lavoratori di cui ai Gruppi 1), 2) e 3) [...] la
  retribuzione fino alla metà o alla fine del mese in corso, a seconda che il
  licenziamento avvenga entro la prima o entro la seconda quindicina", but the days
  served alone for a resignation or in the first month.  The Gruppo 3 are the
  qualifiche speciali;
- art. 15 B 3 (p. 70): the EAR, 190.00 for the A and 100.00 for the B, "potranno
  essere assorbiti dal superminimo individuale"; chapter XVII (p. 269) 180.00 and
  158.00 for the Q1 and the Q2;
- Appendix 3, art. 31 point 2 (p. 364): the operatore di vendita who handles money
  has "una indennità pari al 6% dei rispettivi minimi tabellari mensili [...] in
  vigore al 1° gennaio di ciascun anno": of 2,008.03 for the D, 2,169.25 for the C,
  1,956.03 for the D of the Fibre, 1,790.44 for that of the Abrasivi.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.working_time.subsector.rules import with_subsector
from tests.knowledge.italian_payroll_engine.chimica_cases import CCNL, month
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_MANUAL, _OFFICE = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_FIRED, _LEFT = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_QS = frozenset({"qualifica_speciale"})
_NONE: frozenset[str] = frozenset()


@pytest.mark.parametrize(
    ("category", "roles", "hired", "day", "cause", "pay"),
    [
        (_MANUAL, _QS, date(2026, 7, 1), 10, _FIRED, "1203.21"),
        (_MANUAL, _QS, date(2026, 7, 1), 20, _FIRED, "2420.26"),
        (_OFFICE, _NONE, date(2026, 7, 1), 20, _FIRED, "2420.26"),
        (_MANUAL, _NONE, date(2026, 7, 1), 20, _FIRED, "1535.14"),
        (_MANUAL, _QS, date(2026, 7, 1), 20, _LEFT, "1535.14"),
        (_MANUAL, _QS, date(2026, 8, 24), 20, _FIRED, "1535.14"),
    ],
    ids=[
        "qualifica-speciale-first-half",
        "qualifica-speciale-second-half",
        "impiegato",
        "operaio",
        "resigned",
        "first-month",
    ],
)
def test_a_dismissal_in_the_probation(
    category: WorkerCategory,
    roles: frozenset[str],
    hired: date,
    day: int,
    cause: TerminationCause,
    pay: str,
) -> None:
    """To the 15th or to the 30th; the others the days served.

    11 working days from the 16th are 88 hours of 1/175, 1,217.05; 8 from the 21st
    are 64 hours, 885.12.
    """
    result = run(
        "regular",
        9,
        ccnl=CCNL,
        period=EmploymentPeriod(
            hired,
            date(2026, 9, day),
            probation_until=date(2026, 12, 31),
            ended_by=cause,
        ),
        employment={"level_code": "D1", "category": category, "roles": roles},
        employer={"second_level_premium": True},
    )
    (month_pay,) = [i for i in result.pay_items if i.kind == "base_salary_earning"]

    assert month_pay.amount == Decimal(pay)


@pytest.mark.parametrize(
    ("level", "sector", "superminimo", "more"),
    [
        ("A1", None, 250, 60),
        ("B1", None, 250, 150),
        ("A1", None, 100, 0),
        ("Q1", "lubrificanti", 250, 70),
        ("Q2", "lubrificanti", 250, 92),
        ("A1", "abrasivi", 250, 60),
        ("A1", "fibre", 250, 60),
    ],
    ids=["A1", "B1", "A1-part", "Q1", "Q2", "A1-abrasivi", "A1-fibre"],
)
def test_the_ear_the_superminimo_absorbs(
    level: str, sector: str | None, superminimo: int, more: int
) -> None:
    """The superminimo adds what is above the EAR, never less than nothing."""
    category = _OFFICE if level == "B1" else WorkerCategory.QUADRO
    element = IndividualElement("superminimo_assorbe_ear", Decimal(superminimo))
    facts = {"category": category}
    plain = month(9, level, sector, employment=facts)
    paid = month(
        9, level, sector, employment={**facts, "individual_elements": (element,)}
    )

    assert paid.period_gross - plain.period_gross == more


def test_another_superminimo_leaves_the_ear() -> None:
    """The absorption is a choice of the firm: 250.00 more."""
    element = IndividualElement("superminimo", Decimal(250))
    facts = {"category": WorkerCategory.QUADRO}
    paid = month(9, "A1", employment={**facts, "individual_elements": (element,)})

    assert paid.period_gross == Decimal("3338.48") + 190 + 250


_CASH = frozenset({"maneggio_denaro_vendita"})


@pytest.mark.parametrize(
    ("level", "sector", "amount"),
    [
        ("D1", None, "120.48"),
        ("C1", None, "130.16"),
        ("D1", "fibre", "117.36"),
        ("D1", "abrasivi", "107.43"),
    ],
    ids=["D1", "C1", "fibre", "abrasivi"],
)
def test_the_money_handling_of_the_sales_operator(
    level: str, sector: str | None, amount: str
) -> None:
    """The minimo of 1 January 2026, also after the increase of July."""
    plain = month(9, level, sector, employment={"category": _OFFICE})
    paid = month(9, level, sector, employment={"category": _OFFICE, "roles": _CASH})

    assert paid.period_gross - plain.period_gross == Decimal(amount)


def test_the_money_handling_in_the_tredicesima() -> None:
    """2,420.26 and 120.48, a monthly pay de facto (art. 17)."""
    result = month(12, kind="thirteenth", employment={"roles": _CASH})

    assert result.period_gross == Decimal("2540.74")


@pytest.mark.parametrize(
    ("level", "sector", "amount"),
    [
        ("E1", None, "103.07"),
        ("D1", None, "114.00"),
        ("C1", None, "123.26"),
        ("B1", None, "138.25"),
        ("E1", "fibre", "101.75"),
        ("D1", "fibre", "111.36"),
        ("C1", "fibre", "122.72"),
        ("B1", "fibre", "135.25"),
        ("E1", "abrasivi", "96.41"),
        ("D1", "abrasivi", "101.79"),
        ("C1", "abrasivi", "113.52"),
        ("B1", "abrasivi", "129.92"),
    ],
)
def test_the_money_handling_of_2024(
    level: str, sector: str | None, amount: str
) -> None:
    """6% of the minimi "Dal 1° gennaio 2024" (Intesa of 8 January 2024, pp. 2-4).

    1,717.87, 1,900.03, 2,054.25, 2,304.22; Fibre 1,695.87, 1,856.03, 2,045.25,
    2,254.22; Abrasivi 1,606.79, 1,696.44, 1,892.05, 2,165.38.  No tax year 2024 is
    in the bundle: the table is read as the engine reads it.
    """
    ccnl = load_ccnl(CCNL)
    if sector is not None:
        ccnl, _ = with_subsector(ccnl, sector, None, level_code=level)
    (owed,) = (
        a.monthly.value_at(date(2024, 9, 1))
        for a in ccnl.level_by_code(level).fixed_allowances
        if a.code == "INDENNITA_MANEGGIO_DENARO_VENDITA"
    )

    assert owed == Decimal(amount)
