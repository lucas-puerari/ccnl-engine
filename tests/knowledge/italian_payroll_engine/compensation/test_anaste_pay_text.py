"""ANASTE: the minimi, the increments, the 13th and the allowances.

CCNL 2026-2028, signed on 9 October 2026 (sha256 e02bac8a5fd3587d...), PDF
pages; the CCNL 2023-2025 (sha256 0104ada3fe1307dc...) where named.

- Art. 69 (pp. 63-64): "Tabellare vigente" until 30 September 2026, then the
  tables of 1 October 2026, 1 January 2027 and 1 January 2028; level 4 has
  40.00, 25.00 and 25.00 more.  The Verbale integrativo of 16 December 2025
  gives level 1 a minimo of 1.224,94 before 1 August 2025.
- Art. 73 (p. 65): "scatti triennali [...] fino ad un massimo di 10 scatti", to
  who "abbiano compiuto la maggiore età", "dal primo giorno del mese
  immediatamente successivo a quello in cui si compie il triennio".
- Art. 70 (p. 64): 77.47 to the quadri "in aggiunta a ciascuna mensilità";
  155.00 to the infermieri "per soli 12 mesi annui".
- Art. 68 (p. 63): the hour is a 164th of a closed list without the 155.00.
- Arts. 74 and 75 (p. 66): the 13th by twelfths, "pari o superiori ai 15
  giorni"; the 14th is "già inserito e calcolato nel minimo conglobato".
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.working_time.event_kinds import OvertimeKind
from tests.knowledge.italian_payroll_engine.anaste_cases import CCNL, anaste_run
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

pytestmark = pytest.mark.census("istituzioni-servizi-socio-assistenziali-anaste")

#: Level, minimo before August 2025, of August 2025, October 2026, January
#: 2027 and January 2028, one increment.
_TABLE = [
    ("Q", "2014.24", "2130.15", "2184.70", "2218.79", "2252.88", "35.12"),
    ("10", "1864.82", "1972.13", "2022.63", "2054.19", "2085.75", "33.57"),
    ("9", "1790.45", "1893.48", "1941.97", "1972.27", "2002.57", "30.99"),
    ("8", "1673.30", "1769.59", "1814.90", "1843.22", "1871.54", "30.47"),
    ("7", "1657.55", "1752.93", "1797.82", "1825.87", "1853.92", "29.95"),
    ("6", "1604.06", "1696.37", "1739.81", "1766.96", "1794.11", "28.92"),
    ("5", "1547.98", "1637.06", "1678.98", "1705.18", "1731.38", "28.41"),
    ("4", "1477.10", "1562.10", "1602.10", "1627.10", "1652.10", "27.89"),
    ("3S", "1442.05", "1525.03", "1564.08", "1588.49", "1612.90", "27.63"),
    ("3", "1406.99", "1487.96", "1526.06", "1549.87", "1573.68", "27.37"),
    ("2", "1314.48", "1390.12", "1425.72", "1447.97", "1470.22", "26.86"),
    ("1", "1224.94", "1295.43", "1328.60", "1349.33", "1370.06", "25.31"),
]
_LEVELS = [row[0] for row in _TABLE]
_NURSE = frozenset({"infermiere"})


@pytest.mark.parametrize("row", _TABLE, ids=_LEVELS)
def test_the_tables_of_the_minimo(row: tuple[str, ...]) -> None:
    """Each column from the first day of its month, paid in 2026."""
    level, before, august, october, next_year, last, _ = row
    (rule,) = (lv for lv in load_ccnl(CCNL).levels if lv.code == level)
    days = [
        (date(2025, 7, 31), before),
        (date(2026, 9, 30), august),
        (date(2026, 12, 31), october),
        (date(2027, 12, 31), next_year),
        (date(2028, 1, 1), last),
    ]

    assert [rule.base_salary.value_at(day) for day, _ in days] == [
        Decimal(value) for _, value in days
    ]
    assert amounts(anaste_run(level=level, month=9), "base_salary") == [Decimal(august)]
    assert amounts(anaste_run(level=level, month=10), "base_salary") == [
        Decimal(october)
    ]


@pytest.mark.parametrize("row", _TABLE, ids=_LEVELS)
def test_the_amount_of_an_increment(row: tuple[str, ...]) -> None:
    """Hired on 1 March 2023: the first increment from March 2026."""
    hired = date(2023, 3, 1)

    assert amounts(anaste_run(level=row[0], hired=hired), "seniority") == [
        Decimal(row[-1])
    ]
    assert amounts(anaste_run(level=row[0], hired=hired, month=2), "seniority") == []


@pytest.mark.parametrize(
    ("hired", "month", "increments"),
    [
        (date(2023, 3, 15), 3, 0),
        (date(2023, 3, 15), 4, 1),
        (date(1990, 1, 1), 3, 10),
    ],
    ids=["month-of-the-third-year", "month-after", "maximum"],
)
def test_when_an_increment_starts(hired: date, month: int, increments: int) -> None:
    """The first of the month after the three years; ten at most."""
    paid = sum(amounts(anaste_run(hired=hired, month=month), "seniority"), Decimal(0))

    assert paid == Decimal("27.89") * increments


def test_the_service_before_the_age_of_eighteen() -> None:
    """Hired on 1 March 2023, of age in June 2024: no increment in 2026."""
    hired = date(2023, 3, 1)
    service = SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS)
    minor = replace(service, birth_date=date(2006, 6, 10))
    result = anaste_run(hired=hired, seniority=minor)

    assert amounts(result, "seniority") == []


def test_the_quadri_allowance_is_in_every_payment_and_in_the_hour() -> None:
    """2,130.15 + 77.47 = 2,207.62; ten hours at 25% over 164 are 168.26."""
    overtime = OvertimeEvent(date(2026, 3, 10), Decimal(10), kind=OvertimeKind.WEEKDAY)
    thirteenth = PayrollRun.thirteenth(2026, 12)

    assert anaste_run(level="Q").period_gross == Decimal("2207.62")
    assert anaste_run(level="Q", month=12, run=thirteenth).period_gross == Decimal(
        "2262.17"
    )
    assert anaste_run(overtime, level="Q").period_gross == Decimal("2375.88")


@pytest.mark.parametrize(
    ("level", "minimo", "december"),
    [
        ("6", "1696.37", "1739.81"),
        ("7", "1752.93", "1797.82"),
        ("8", "1769.59", "1814.90"),
    ],
)
def test_the_allowance_of_the_nurses(level: str, minimo: str, december: str) -> None:
    """155.00 a month at the three levels that name them, not on the 13th."""
    thirteenth = PayrollRun.thirteenth(2026, 12)

    assert anaste_run(level=level, roles=_NURSE).period_gross == Decimal(
        minimo
    ) + Decimal("155.00")
    assert anaste_run(
        level=level, roles=_NURSE, month=12, run=thirteenth
    ).period_gross == Decimal(december)


def test_the_nurse_allowance_is_out_of_the_hour_and_in_the_tfr() -> None:
    """1,696.37 / 164 x 1.25 x 10 = 129.30; the quota has the 155.00.

    1,851.37 / 13.5 less 0.50% is 127.88, 1,696.37 alone 117.18.
    """
    overtime = OvertimeEvent(date(2026, 3, 10), Decimal(10), kind=OvertimeKind.WEEKDAY)
    nurse, other = (
        anaste_run(level="6", roles=roles) for roles in (_NURSE, frozenset[str]())
    )

    assert anaste_run(overtime, level="6", roles=_NURSE).period_gross == Decimal(
        "1980.67"
    )
    assert tfr_quota(nurse) == Decimal("127.88")
    assert tfr_quota(other) == Decimal("117.18")


@pytest.mark.parametrize(
    ("hired", "pay"),
    [
        (date(2024, 3, 1), "1602.10"),
        (date(2026, 5, 17), "1068.07"),
        (date(2026, 5, 18), "934.56"),
    ],
    ids=["whole-year", "fifteen-days", "fourteen-days"],
)
def test_the_thirteenth_by_twelfths(hired: date, pay: str) -> None:
    """Twelve, eight and seven twelfths of 1,602.10."""
    result = anaste_run(hired=hired, month=12, run=PayrollRun.thirteenth(2026, 12))

    assert result.period_gross == Decimal(pay)


def test_there_is_no_fourteenth() -> None:
    """Thirteen payments a year."""
    months = load_ccnl(CCNL).parameters.additional_months

    assert months.value_at(date(2026, 6, 30)) == Decimal(13)


def test_a_fixed_term_and_an_agency_worker_have_the_pay_of_the_level() -> None:
    """Arts. 25 and 25 bis (pp. 30-34): the same job, the same minimo."""
    term = FixedTerm(renewals=0, term_ends_on=date(2026, 12, 31))
    period = EmploymentPeriod(date(2026, 1, 1), date(2026, 12, 31))
    result = anaste_run(contract_type=term, employment_period=period)

    assert result.period_gross == Decimal("1562.10")
