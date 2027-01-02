"""Cooperative e consorzi agricoli: tables, quadri, apprentices, seniority, OTD.

Accord of 19 July 2024, All. n. 1 (PDF p. 19, page image): the monthly minimi
from 1 May 2025, 1 May 2026 and 1 February 2027 (the 2024 and 2025 tax years
of agriculture are not in the bundle).  Art. 60 (pp.
14-15): a fixed-term operaio has a terzo elemento of 30.44% on the hourly
minimo, the hour being the month over 169.  CCNL 2024-2027 (FLAI copy, PDF p.
93), art. 45: "A decorrere dal 1°agosto 2024 [...] euro 230,00 mensili per i
quadri [...] di 1° livello", paid in every monthly payment.

Text of 2019-2023 (UILA copy).  Art. 24 (PDF pp. 40, 42): the apprentice is
two levels below for 12 months, one below for 12, then arrived, and the
impiegati skip the 5th ("7°-6°-4°"); to the 6th, arrived after the first
period; a seasonal one is a level below for half.  Art. 49 (p. 67): a scatto
each two years, at most 12.  Art. 61 (p. 81): operai, at most 5.  Art. 66 and
its statement (pp. 85-86): 8.63% for a fixed-term operaio, on the overtime
hours too when the overtime is constant.  P. 75: the terzo elemento is paid on
the overtime hours too.

March 2026, level 5: 1635.38 / 169 x 100 = 967.68; x 30.44% = 294.56; x 8.63%
= 83.51.  Ten overtime hours more: 1635.38 / 169 x 110 x 30.44% = 324.02 and
x 10 x 8.63% = 8.35, so the TFR is 91.86.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.inputs import ContractType
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("cooperative-consorzi-agricoli")

_ID = "cooperative-consorzi-agricoli"
_IMPIEGATO = WorkerCategory.IMPIEGATO
_OPERAIO = WorkerCategory.OPERAIO


def _run(
    level: str,
    category: WorkerCategory | None = _IMPIEGATO,
    *events: WorkEvent,
    year: int = 2026,
    month: int = 3,
    contract: ContractType | None = None,
    hired: date | None = None,
    hours: int | None = None,
) -> PeriodResult:
    since = hired or date(year, 1, 1)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id=_ID,
                level_code=level,
                category=category,
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(since),
                seniority=SeniorityFact.since(since, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=events,
                ordinary_hours_worked=None
                if hours is None
                else ContributableHours(Decimal(hours)),
            ),
        )
    )


def _item(result: PeriodResult, prefix: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.item_id.startswith(prefix)]


_LEVELS = ("1", "2", "3", "4", "5", "6", "7", "np")


@pytest.mark.parametrize(
    ("year", "month", "table"),
    [
        # the table of 1 May 2025, still in force in March 2026
        (2026, 3, "2235.08 2009.35 1849.52 1719.73 1635.38 1588.01 1473.36 1242.82"),
        (2026, 5, "2269.24 2040.06 1877.79 1746.02 1660.38 1612.28 1495.88 1261.82"),
        (2027, 2, "2303.40 2070.77 1906.06 1772.31 1685.38 1636.55 1518.40 1280.82"),
    ],
    ids=["2025-05", "2026-05", "2027-02"],
)
def test_the_eight_minimi_of_each_tranche(year: int, month: int, table: str) -> None:
    """All. n. 1: levels 1 to 7 and the non-professional area."""
    paid = [
        _item(_run(level, None, year=year, month=month), "base_salary")
        for level in _LEVELS
    ]

    assert paid == [[Decimal(a)] for a in table.split()]


def test_the_function_allowance_of_a_first_level_quadro() -> None:
    """Art. 45: 230.00 a month beside the minimo."""
    result = _run("1", WorkerCategory.QUADRO)

    assert Decimal("230.00") in [i.amount for i in result.pay_items]


@pytest.mark.parametrize(
    ("level", "category", "months", "seasonal", "paid"),
    [
        ("4", _IMPIEGATO, 0, False, "1473.36"),
        ("4", _IMPIEGATO, 12, False, "1588.01"),
        ("4", _IMPIEGATO, 24, False, "1719.73"),
        ("4", _OPERAIO, 0, False, "1588.01"),
        ("4", _OPERAIO, 12, False, "1635.38"),
        ("6", _OPERAIO, 0, False, "1242.82"),
        ("6", _OPERAIO, 12, False, "1588.01"),
        ("4", _IMPIEGATO, 5, True, "1588.01"),
        ("4", _IMPIEGATO, 6, True, "1719.73"),
        ("5", _OPERAIO, 5, True, "1588.01"),
        ("5", _OPERAIO, 6, True, "1635.38"),
    ],
    ids=[
        "impiegato-first",
        "impiegato-second",
        "impiegato-third",
        "operaio-first",
        "operaio-second",
        "sixth-first",
        "sixth-second",
        "seasonal-impiegato-below",
        "seasonal-impiegato-arrived",
        "seasonal-operaio-below",
        "seasonal-operaio-arrived",
    ],
)
def test_the_level_paid_to_an_apprentice(
    level: str, category: WorkerCategory, months: int, *, seasonal: bool, paid: str
) -> None:
    """Art. 24: the minimo of the level of the period, March 2026."""
    contract = (
        Apprentice(months_elapsed=months, fixed_term=True, programme_months=12)
        if seasonal
        else Apprentice(months_elapsed=months)
    )
    result = _run(level, category, contract=contract)

    assert _item(result, "base_salary") == [Decimal(paid)]


@pytest.mark.parametrize(
    ("category", "level", "amount"),
    [
        (_IMPIEGATO, "1", "33.05"),
        (_IMPIEGATO, "2", "29.44"),
        (_IMPIEGATO, "3", "26.86"),
        (_IMPIEGATO, "4", "24.79"),
        (_IMPIEGATO, "6", "23.76"),
        (_IMPIEGATO, "7", "22.21"),
        (_OPERAIO, "3", "12.20"),
        (_OPERAIO, "4", "11.93"),
        (_OPERAIO, "5", "11.39"),
        (_OPERAIO, "6", "10.85"),
        (_OPERAIO, "7", "9.44"),
    ],
    ids=lambda v: v if isinstance(v, str) else v.value,
)
def test_one_biennium_of_each_level(
    category: WorkerCategory, level: str, amount: str
) -> None:
    """Arts. 49 and 61: hired in January 2024, one scatto in March 2026."""
    result = _run(level, category, hired=date(2024, 1, 1))

    assert _item(result, "seniority") == [Decimal(amount)]


@pytest.mark.parametrize(
    ("category", "level", "hired", "amount"),
    [
        # 12 x 26.86, also after thirteen biennia
        (_IMPIEGATO, "3", 2002, "322.32"),
        (_IMPIEGATO, "3", 2000, "322.32"),
        # 5 x 12.20, also after six biennia
        (_OPERAIO, "3", 2016, "61.00"),
        (_OPERAIO, "3", 2014, "61.00"),
    ],
    ids=["impiegato-12", "impiegato-13", "operaio-5", "operaio-6"],
)
def test_the_last_biennium(
    category: WorkerCategory, level: str, hired: int, amount: str
) -> None:
    """Twelve scatti of an impiegato, five of an operaio."""
    result = _run(level, category, hired=date(hired, 1, 1))

    assert _item(result, "seniority") == [Decimal(amount)]


@pytest.mark.parametrize(
    ("constant", "third", "tfr"),
    [(None, "294.56", "83.51"), (True, "324.02", "91.86")],
    ids=["ordinary-hours", "constant-overtime"],
)
def test_the_fixed_term_operaio(constant: bool | None, third: str, tfr: str) -> None:
    """100 hours at level 5: terzo elemento apart, out of the TFR."""
    events = (
        ()
        if constant is None
        else (OvertimeEvent(date(2026, 3, 11), Decimal(10), non_occasional=constant),)
    )
    result = _run("5", _OPERAIO, *events, contract=FixedTerm(), hours=100)

    assert _item(result, "base_salary") == [Decimal("967.68")]
    assert _item(result, "terzo_elemento")[0] == Decimal(third)
    assert sum(_item(result, "tfr"), Decimal(0)) == Decimal(tfr)
