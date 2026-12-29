"""Area comunicazione: the minimum, the higher duties, the tredicesima.

Signed text of 27 February 2018 and verbale of 25 November 2024, PDF pages.

- Verbale (pp. 2-3): one table of the "Imprese artigiane", one of the "PMI", from 1
  March and 1 November 2026.
- Art. 35 bis (2018, p. 32): in a temporary assignment to the duties of a higher level
  "il lavoratore ha diritto al trattamento economico-normativo corrispondente alle
  mansioni svolte".
- Arts. 61 and 66 (pp. 52 and 55): the tredicesima is "una mensilità globale di fatto",
  by twelfths; "La frazione di mese superiore a 15 giorni sarà considerata come mese
  intero".
- Verbale of 15 July 2026 on the quadri (p. 2): 51.65 from 1 August 2026, and "nulla è
  dovuto a titolo di arretrati".
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollEngine, PayrollRun
from italian_payroll_engine.employment.change.inputs import EmploymentChange
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    TaxSector,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)
from tests.knowledge.italian_payroll_engine.comunicazione_cases import (
    BOTH_FUNDS,
    CCNL_ID,
    artisan,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_O, _I = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_Q = WorkerCategory.QUADRO
_LEVELS = ("1A", "1B", "2", "3", "4", "5bis", "5", "6")
_CRAFT_MARCH = "2541.72 2215.27 2078.20 1949.12 1808.56 1654.35 1581.74 1489.48"
_CRAFT_NOVEMBER = "2597.94 2264.27 2124.16 1992.23 1848.56 1690.94 1616.72 1522.42"
_PMI_MARCH = "2558.58 2229.97 2091.99 1962.05 1820.56 1665.32 1592.24 1499.37"
_PMI_NOVEMBER = "2624.63 2287.54 2146.00 2012.70 1867.56 1708.31 1633.35 1538.08"


@pytest.mark.parametrize(
    ("firms", "month", "table"),
    [
        (("artigianato", "ict"), 3, _CRAFT_MARCH),
        (("artigianato", "ict"), 11, _CRAFT_NOVEMBER),
        (("pmi", "pmi_ict"), 3, _PMI_MARCH),
        (("pmi", "pmi_ict"), 11, _PMI_NOVEMBER),
    ],
    ids=["craft-march", "craft-november", "pmi-march", "pmi-november"],
)
def test_the_tables_of_2026(firms: tuple[str, ...], month: int, table: str) -> None:
    """An ICT firm has the table of its size."""
    for firm in firms:
        found = [
            commercio_run(
                month=month,
                employer=EmployerProfile(headcount=Headcount(10), subsector=firm),
                ccnl_id=CCNL_ID,
                level_code=level,
                category=_Q if level == "1A" else _I,
                employment_period=EmploymentPeriod(date(2026, 1, 1)),
            )
            for level in _LEVELS
        ]
        assert [amounts(r, "base_salary") for r in found] == [
            [Decimal(value)] for value in table.split()
        ]


@pytest.mark.parametrize(("month", "paid"), [(7, []), (8, ["51.65"])])
def test_the_quadri_allowance_and_the_months_before(
    month: int, paid: list[str]
) -> None:
    """Nothing before August 2026, not even as arrears."""
    result = artisan(level="1A", category=_Q, month=month)

    assert amounts(result, "allowance_IND_FUN") == [Decimal(x) for x in paid]


@pytest.mark.parametrize(
    ("category", "base", "seniority"),
    [(_O, "1724.44", "24.46"), (_I, "1719.59", "24.40")],
)
def test_the_duties_of_a_higher_level(
    category: WorkerCategory, base: str, seniority: str
) -> None:
    """Level 5bis, at level 4 from the 9th to the 20th of March.

    Operaio, 10 of 22 days: 1,654.35 x 12 / 22 + 1,808.56 x 10 / 22 = 902.37 + 822.07.
    Impiegato, by twenty-sixths, 11 days: 954.43 + 765.16.  The two increments, 23.76
    and 25.30, follow the level of the day, and in April are
    those of level 5bis again.
    """
    hired = date(2022, 1, 1)
    worker = replace(
        commercio_l4(),
        ccnl_id=CCNL_ID,
        level_code="5bis",
        category=category,
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
    )
    plan = replace(
        year(worker),
        employment_changes=(
            EmploymentChange(date(2026, 3, 9), level_code="4"),
            EmploymentChange(date(2026, 3, 21), level_code="5bis"),
        ),
    )

    results = PayrollEngine.bundled().calculate_competence_year(plan).period_results
    result, april = results[2:4]

    assert amounts(result, "base_salary") == [Decimal(base)]
    assert amounts(result, "seniority") == [Decimal(seniority)]
    assert amounts(april, "base_salary") == [Decimal("1654.35")]
    assert amounts(april, "seniority") == [Decimal("23.76")]


@pytest.mark.parametrize(
    ("level", "category", "hired", "paid"),
    [
        pytest.param("4", _O, date(2020, 1, 1), "1886.51", id="operaio"),
        pytest.param("4", _I, date(2020, 1, 1), "1886.51", id="impiegato"),
        pytest.param("4", _O, date(2026, 3, 16), "1540.47", id="operaio-16-days"),
        pytest.param("4", _O, date(2026, 3, 17), "1386.42", id="operaio-15-days"),
        pytest.param("4", _I, date(2026, 3, 16), "1540.47", id="impiegato-16-days"),
        pytest.param("4", _I, date(2026, 3, 17), "1386.42", id="impiegato-15-days"),
        pytest.param("1A", _Q, date(2026, 1, 1), "2649.59", id="quadro"),
    ],
)
def test_the_tredicesima(
    level: str, category: WorkerCategory, hired: date, paid: str
) -> None:
    """The pay of December: 1,848.56 and three increments; ten or nine twelfths."""
    result = commercio_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        employer=EmployerProfile(
            headcount=Headcount(10),
            inps_sector=TaxSector.ARTIGIANATO,
            contractual_funds=BOTH_FUNDS,
        ),
        ccnl_id=CCNL_ID,
        level_code=level,
        category=category,
        employment_period=EmploymentPeriod(hired),
    )

    assert result.period_gross == Decimal(paid)
