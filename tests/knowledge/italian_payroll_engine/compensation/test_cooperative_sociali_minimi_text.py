"""Cooperative sociali: the tables of the minimi and of the scatti.

CCNL 2023-2025, Legacoopsociali edition (sha256
3ed1d09098959f8b7fb50da86d4f6f1bf3a22023bf1d8852614899ed88919440).

- Art. 76 (PDF p. 106): the minimi from 02/2024, 10/2024 and 10/2025, the same
  as the tables signed on 5 March 2024 (CNEL T151 183378, pp. 2, 3, 6 and 7,
  sha256 0f2a3a4135ea), which print three scatti of C3 at 61,98.
- Art. 80 (pp. 110-111): "per ogni biennio" one scatto, "per un massimo di 5",
  from the first day of the month after the biennio.  C3 is printed 20,63; it
  is paid as D1, 20.66: "Le posizioni C3 e D1 hanno uguale parametro e
  retribuzione" (p. 84).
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
    Permanent,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.census("cooperative-sociali")

#: Level, minimo from February 2024, October 2024 and October 2025, scatto.
_TABLE = [
    ("A1", "1307.22", "1333.54", "1359.85", "11.62"),
    ("A2", "1319.37", "1345.95", "1372.53", "13.43"),
    ("B", "1381.00", "1408.89", "1436.79", "16.27"),
    ("C1", "1485.21", "1515.21", "1545.21", "18.59"),
    ("C2", "1529.48", "1560.27", "1591.06", "19.63"),
    ("C3", "1574.41", "1605.99", "1637.57", "20.66"),
    ("D1", "1574.41", "1605.99", "1637.57", "20.66"),
    ("D2", "1660.99", "1694.41", "1727.83", "23.24"),
    ("D3", "1768.09", "1803.62", "1839.15", "26.86"),
    ("E1", "1768.09", "1803.62", "1839.15", "26.86"),
    ("E2", "1908.58", "1947.00", "1985.42", "31.50"),
    ("F1", "2107.81", "2150.18", "2192.54", "39.51"),
    ("F2", "2407.25", "2455.67", "2504.09", "46.48"),
]
_LEVELS = [row[0] for row in _TABLE]


def _gross(level: str, hired: date) -> Decimal:
    return (
        PayrollEngine
        .bundled()
        .calculate_period(
            PeriodInput(
                run=PayrollRun.regular(2026, 3),
                payment_date=date(2026, 3, 27),
                employment=Employment(
                    ccnl_id="cooperative-sociali",
                    level_code=level,
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(hired, None),
                    seniority=SeniorityFact.since(
                        hired, SenioritySource.EMPLOYER_RECORDS
                    ),
                    roles=frozenset(),
                ),
                employer=EmployerProfile(headcount=Headcount(20)),
            )
        )
        .period_gross
    )


@pytest.mark.parametrize(
    ("level", "february", "october", "last", "_scatto"), _TABLE, ids=_LEVELS
)
def test_the_three_tranches_of_the_minimo(
    level: str, february: str, october: str, last: str, _scatto: str
) -> None:
    """Each column holds from the first day of its month."""
    series = load_ccnl("cooperative-sociali").level_by_code(level).base_salary
    days = {
        date(2024, 2, 1): february,
        date(2024, 9, 30): february,
        date(2024, 10, 1): october,
        date(2025, 9, 30): october,
        date(2025, 10, 1): last,
        date(2026, 12, 31): last,
    }

    assert {d: series.value_at(d) for d in days} == {
        d: Decimal(v) for d, v in days.items()
    }


@pytest.mark.parametrize(
    ("level", "_february", "_october", "minimo", "scatto"), _TABLE, ids=_LEVELS
)
def test_the_month_with_the_scatti(
    level: str, _february: str, _october: str, minimo: str, scatto: str
) -> None:
    """No scatto after a year, five after twelve."""
    assert _gross(level, date(2025, 3, 1)) == Decimal(minimo)
    assert _gross(level, date(2014, 3, 1)) == Decimal(minimo) + 5 * Decimal(scatto)


@pytest.mark.parametrize(
    ("hired", "scatti"),
    [
        (date(2024, 3, 2), 0),
        (date(2024, 2, 20), 1),
        (date(2018, 2, 20), 4),
        (date(2016, 2, 20), 5),
    ],
    ids=["biennio-in-march", "biennio-in-february", "four", "five"],
)
def test_a_scatto_starts_the_month_after_its_biennio(hired: date, scatti: int) -> None:
    """March 2026 at C1."""
    assert _gross("C1", hired) == Decimal("1545.21") + scatti * Decimal("18.59")
