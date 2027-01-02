"""Logistica, the pay tables of the testo unico (pp. 80-85, page images).

The minimi contrattuali plus the EPA of each tranche (1.1.2025, 1.1.2026,
1.1.2027, 1.6.2027) for both staffs, the EDR of the agreement of 18 May 2021
and the EDR of art. 60 c. 8 for the workers in service on 26 January 2011.

The printed Totale is not always the sum of its parts: F2 reads 1.909,20 and
1.948,15 for 1.879,14 + 30,00 and 1.918,09 + 30,00, and the 1.1.2027 staff
table adds the minimi of 1.6.2027.  The bundle keeps the minimo of the
tranche as the base pay and its EPA as the allowance EPA, apart: art. 57
c. 8 applies the apprentice percentage to the minimo alone (maintainer
decision of 2026-12-19); level 6°J leaves the table from 2026: only its
2025 tranche is checked here.


Art. 6 (p. 25): level 6°J "avrà termine inderogabilmente il 31 dicembre
2025", its workers passing to level 6: January 2026 pays 1,625.41 + 23.33 of
EPA + 8.26 of EDR, 1,657.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_DAYS = (date(2025, 6, 1), date(2026, 6, 1), date(2027, 3, 1), date(2027, 7, 1))

# Minimo and EPA of 1.1.2025, 1.1.2026, 1.1.2027 and 1.6.2027.
_STAFF_TABLE = {
    "Q": (
        ("2477.10", "46.67"),
        ("2528.31", "46.67"),
        ("2528.31", "93.34"),
        ("2541.12", "140.00"),
    ),
    "1": (
        ("2326.61", "36.67"),
        ("2374.79", "36.67"),
        ("2374.79", "73.34"),
        ("2386.84", "110.00"),
    ),
    "2": (
        ("2137.31", "36.67"),
        ("2181.55", "36.67"),
        ("2181.55", "73.34"),
        ("2192.61", "110.00"),
    ),
    "3S": (
        ("1930.37", "30.00"),
        ("1970.37", "30.00"),
        ("1970.37", "60.00"),
        ("1980.37", "90.00"),
    ),
    "3": (
        ("1878.05", "30.00"),
        ("1916.84", "30.00"),
        ("1916.84", "60.00"),
        ("1926.54", "90.00"),
    ),
    "4": (
        ("1786.59", "26.67"),
        ("1823.56", "26.67"),
        ("1823.56", "53.34"),
        ("1832.80", "80.00"),
    ),
    "4J": (
        ("1740.19", "26.67"),
        ("1776.25", "26.67"),
        ("1776.25", "53.34"),
        ("1785.27", "80.00"),
    ),
    "5": (
        ("1703.16", "23.33"),
        ("1738.31", "23.33"),
        ("1738.31", "46.66"),
        ("1747.10", "70.00"),
    ),
    "6": (
        ("1592.38", "23.33"),
        ("1625.41", "23.33"),
        ("1625.41", "46.66"),
        ("1633.67", "70.00"),
    ),
    "6J": (("1464.53", "0"),),
}
_TRAVEL_TABLE = {
    "C3": (
        ("1931.46", "50.00"),
        ("1971.61", "50.00"),
        ("1971.61", "100.00"),
        ("1981.65", "150.00"),
    ),
    "B3": (
        ("1930.37", "40.00"),
        ("1970.37", "40.00"),
        ("1970.37", "80.00"),
        ("1980.37", "120.00"),
    ),
    "A3": (
        ("1929.29", "33.33"),
        ("1969.14", "33.33"),
        ("1969.14", "66.66"),
        ("1979.11", "100.00"),
    ),
    "F2": (
        ("1879.14", "30.00"),
        ("1918.09", "30.00"),
        ("1918.09", "60.00"),
        ("1927.83", "90.00"),
    ),
    "E2": (
        ("1878.11", "30.00"),
        ("1916.91", "30.00"),
        ("1916.91", "60.00"),
        ("1926.61", "90.00"),
    ),
    "D2": (
        ("1877.03", "30.00"),
        ("1915.68", "30.00"),
        ("1915.68", "60.00"),
        ("1925.34", "90.00"),
    ),
    "H1": (
        ("1819.42", "28.33"),
        ("1856.87", "28.33"),
        ("1856.87", "56.66"),
        ("1866.23", "85.00"),
    ),
    "G1": (
        ("1812.11", "26.67"),
        ("1849.41", "26.67"),
        ("1849.41", "53.34"),
        ("1858.72", "80.00"),
    ),
    "I110": (
        ("1596.56", "10.00"),
        ("1629.65", "10.00"),
        ("1629.65", "20.00"),
        ("1637.91", "30.00"),
    ),
    "I116": (
        ("1683.63", "10.00"),
        ("1718.52", "10.00"),
        ("1718.52", "20.00"),
        ("1727.24", "30.00"),
    ),
    "L110": (
        ("1596.56", "16.67"),
        ("1629.65", "16.67"),
        ("1629.65", "33.34"),
        ("1637.91", "50.00"),
    ),
    "L116": (
        ("1683.63", "16.67"),
        ("1718.52", "16.67"),
        ("1718.52", "33.34"),
        ("1727.23", "50.00"),
    ),
    "L119": (
        ("1727.19", "16.67"),
        ("1762.98", "16.67"),
        ("1762.98", "33.34"),
        ("1771.92", "50.00"),
    ),
}
_EDR_2021 = {
    _STAFF: {
        "Q": "12.80",
        "1": "12.05",
        "2": "11.06",
        "3S": "10.00",
        "3": "9.70",
        "4": "9.24",
        "4J": "9.02",
        "5": "8.79",
        "6": "8.26",
    },
    _TRAVEL: {
        "C3": "10.04",
        "B3": "10.00",
        "A3": "9.96",
        "F2": "9.74",
        "E2": "9.70",
        "D2": "9.66",
        "H1": "9.36",
        "G1": "9.32",
        "I110": "8.27",
        "I116": "8.72",
        "L110": "8.27",
        "L116": "8.72",
        "L119": "8.95",
    },
}
_EDR_2011 = {
    _STAFF: {
        "Q": "12.89",
        "1": "12.07",
        "2": "11.07",
        "3S": "10.00",
        "3": "9.75",
        "4": "9.26",
        "5": "8.84",
        "6": "8.26",
    },
    _TRAVEL: {
        "C3": "10.00",
        "B3": "10.00",
        "A3": "10.00",
        "F2": "9.75",
        "E2": "9.75",
        "D2": "9.75",
        "H1": "9.26",
        "G1": "9.26",
    },
}
_TABLES = [
    *[(_STAFF, lv, t) for lv, t in _STAFF_TABLE.items()],
    *[(_TRAVEL, lv, t) for lv, t in _TRAVEL_TABLE.items()],
]


def _allowances(ccnl: str, code: str) -> dict[str, Decimal]:
    found = {}
    for level in load_ccnl(ccnl).levels:
        if level.code == "6J":  # out of the tables from 2026
            continue
        for allowance in level.fixed_allowances:
            if allowance.code == code:
                found[level.code] = allowance.monthly.value_at(_DAYS[1])
    return found


@pytest.mark.parametrize(
    ("ccnl", "level", "tranches"), _TABLES, ids=[f"{c}-{lv}" for c, lv, _ in _TABLES]
)
def test_the_minimo_and_epa_of_each_tranche(
    ccnl: str, level: str, tranches: tuple[tuple[str, str], ...]
) -> None:
    """The base pay of a level is its minimo, the allowance EPA its EPA."""
    found = next(lv for lv in load_ccnl(ccnl).levels if lv.code == level)
    epa = {a.code: a for a in found.fixed_allowances}.get("EPA")
    days = _DAYS[: len(tranches)]
    got = [
        (
            found.base_salary.value_at(day),
            Decimal(0) if epa is None else epa.monthly.value_at(day),
        )
        for day in days
    ]

    assert got == [(Decimal(m), Decimal(e)) for m, e in tranches]


@pytest.mark.parametrize("ccnl", [_STAFF, _TRAVEL], ids=[_STAFF, _TRAVEL])
def test_the_edr_of_2021(ccnl: str) -> None:
    """EDR ex accordo 18 maggio 2021: 13 payments, no other institute."""
    assert _allowances(ccnl, "EDR_2021") == {
        k: Decimal(v) for k, v in _EDR_2021[ccnl].items()
    }
    for level in load_ccnl(ccnl).levels:
        for allowance in level.fixed_allowances:
            if allowance.code == "EDR_2021":
                assert allowance.months_per_year == 13
                assert allowance.absence_relevant is False


@pytest.mark.parametrize("ccnl", [_STAFF, _TRAVEL], ids=[_STAFF, _TRAVEL])
def test_the_edr_of_2011(ccnl: str) -> None:
    """Art. 60 c. 8: the workers in service on 26 January 2011."""
    assert _allowances(ccnl, "EDR_2011") == {
        k: Decimal(v) for k, v in _EDR_2011[ccnl].items()
    }
    for level in load_ccnl(ccnl).levels:
        for allowance in level.fixed_allowances:
            if allowance.code == "EDR_2011":
                assert allowance.in_service_on == date(2011, 1, 26)


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_junior_level_ends_with_2025() -> None:
    """A 6°J hired in June 2025 is paid as level 6 in January 2026."""
    hired = date(2025, 6, 1)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 27),
            employment=Employment(
                ccnl_id=_STAFF,
                level_code="6J",
                category=WorkerCategory.OPERAIO,
                roles=frozenset(),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                level_started_on=hired,
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
        )
    )

    assert result.period_gross == Decimal("1657.00")
